#!/usr/bin/env python3
"""
generate_and_send.py

Generates personalized PDF certificates from ARC Certificate.png and emails them.

Place in same folder:
- ARC Certificate.png
- Pinyon_Script.zip  (or a .ttf)
- participants.csv    (header: name,email)

Edit SMTP_* variables below before sending.
"""

import os
import re
import csv
import io
import time
import zipfile
import logging
import traceback
import smtplib
from email.message import EmailMessage
from concurrent.futures import ThreadPoolExecutor, as_completed
from PIL import Image, ImageDraw, ImageFont
import pandas as pd

# -------------------------
# CONFIG - EDIT AS NEEDED
# -------------------------
TEMPLATE_PATH = "ARC Certificate.png"       # template filename
FONT_ZIP_PATH = "Pinyon_Script.zip"         # your uploaded zip (set to None if you supply FONT_PATH directly)
FONT_PATH = None                             # auto-filled if zip contains ttf
CSV_PATH = "participants.csv"
OUTPUT_DIR = "certificates"
LOG_DIR = "logs"
SUMMARY_CSV = "send_summary.csv"

# Visual tuning (if the name is slightly off you can tweak NAME_Y_RATIO)
NAME_MAX_WIDTH_RATIO = 0.80   # max allowed name width relative to template width
NAME_Y_RATIO = 0.50           # vertical position ratio (0=top,1=bottom). tuned for your template.
TEXT_COLOR = (148, 110, 45)   # golden color (R,G,B)
SHADOW_COLOR = (50, 50, 50)
FONT_INITIAL_SIZE = 150
FONT_MIN_SIZE = 28
FONT_SHADOW_OFFSET = 3

# Email / SMTP - FILL THESE BEFORE RUN
SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 465
SMTP_USER = "srikarreddybommidi@gmail.com"
SMTP_PASSWORD = "jwwl lhtw veoe xslr"  # use Gmail App Password if using Gmail

EMAIL_SUBJECT = "Certificate of Appreciation – AI Horizon Workshop"
EMAIL_BODY_TEMPLATE = """Dear {name},

Thank you for actively participating in the AI Horizon Workshop. Kindly find your Certificate of Appreciation attached.

Regards,
ARC Team
ICFAI Tech
"""

# Sending behavior
MAX_WORKERS = 2         # recommended 1-3 for Gmail accounts
RATE_LIMIT_SLEEP = 1.0  # seconds between sends (per thread)
MAX_RETRIES = 3
BACKOFF_FACTOR = 2

# -------------------------
# END CONFIG
# -------------------------

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(LOG_DIR, "cert_gen_send.log"), encoding="utf-8"),
        logging.StreamHandler()
    ]
)

def sanitize_filename(name: str) -> str:
    s = re.sub(r"[^\w\s-]", "", name).strip()
    return re.sub(r"\s+", "_", s)

def extract_ttf_from_zip(zip_path: str) -> str:
    if not zip_path or not os.path.isfile(zip_path):
        logging.info("No zip found at %s", zip_path)
        return None
    with zipfile.ZipFile(zip_path, "r") as z:
        ttf_files = [n for n in z.namelist() if n.lower().endswith(".ttf")]
        if not ttf_files:
            logging.error("No .ttf file found inside %s", zip_path)
            return None
        ttf_name = ttf_files[0]
        out_dir = "fonts"
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, os.path.basename(ttf_name))
        with z.open(ttf_name) as src, open(out_path, "wb") as dst:
            dst.write(src.read())
        logging.info("Extracted TTF: %s", out_path)
        return out_path

def load_font_safe(font_path: str, size:int):
    try:
        return ImageFont.truetype(font_path, size)
    except Exception as e:
        logging.error("Failed to load font %s size %d: %s", font_path, size, e)
        return ImageFont.load_default()

def compute_font_size(draw, font_path, text, max_width, start=70, min_size=55):
    size = start
    while size >= min_size:
        font = ImageFont.truetype(font_path, size=size)
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        if tw <= max_width:
            return size, font
        size -= 2
    return min_size, ImageFont.truetype(font_path, min_size)


def generate_certificate_pdf(name: str, template_path: str, font_path: str, output_pdf_path: str):
    img = Image.open(template_path).convert("RGB")
    draw = ImageDraw.Draw(img)
    w, h = img.size

    # Apply improved layout
    max_name_w = int(w * NAME_MAX_WIDTH_RATIO)
    y = int(h * NAME_Y_RATIO)

    size, font = compute_font_size(draw, font_path, name, max_name_w, start=120, min_size=60)
    
    bbox = draw.textbbox((0, 0), name, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]

    x = (w - tw) // 2

    # Draw subtle shadow then main text
    draw.text((x + FONT_SHADOW_OFFSET, y + FONT_SHADOW_OFFSET), name, font=font, fill=SHADOW_COLOR)
    draw.text((x, y), name, font=font, fill=TEXT_COLOR)

    # Save as high-quality PDF
    os.makedirs(os.path.dirname(output_pdf_path) or ".", exist_ok=True)
    img.save(output_pdf_path, "PDF", resolution=300.0)

    logging.info("Saved PDF: %s (font size=%d)", output_pdf_path, size)


def create_email_message(to_email: str, name: str, pdf_bytes: bytes, filename: str):
    body = EMAIL_BODY_TEMPLATE.format(name=name)
    msg = EmailMessage()
    msg["From"] = SMTP_USER
    msg["To"] = to_email
    msg["Subject"] = EMAIL_SUBJECT
    msg.set_content(body)
    msg.add_attachment(pdf_bytes, maintype="application", subtype="pdf", filename=filename)
    return msg

def send_email_with_retry(msg: EmailMessage) -> bool:
    attempt = 0
    delay = 1
    while attempt < MAX_RETRIES:
        try:
            with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT) as server:
                server.login(SMTP_USER, SMTP_PASSWORD)
                server.send_message(msg)
            logging.info("Email sent to %s", msg["To"])
            return True
        except Exception as e:
            attempt += 1
            logging.warning("Send failed to %s (attempt %d/%d): %s", msg["To"], attempt, MAX_RETRIES, e)
            logging.debug(traceback.format_exc())
            if attempt < MAX_RETRIES:
                time.sleep(delay)
                delay *= BACKOFF_FACTOR
    logging.error("Giving up sending to %s", msg["To"])
    return False

def process_row(row, font_path):
    name = str(row.get("name","")).strip()
    email = str(row.get("email","")).strip()
    res = {"name": name, "email": email, "status":"failed", "detail":""}
    if not name or not email:
        res["detail"] = "missing name or email"
        logging.error("Skipping invalid row: %r", row)
        return res
    try:
        safe_name = sanitize_filename(name)
        out_pdf = os.path.join(OUTPUT_DIR, f"{safe_name}.pdf")
        generate_certificate_pdf(name, TEMPLATE_PATH, font_path, out_pdf)
        with open(out_pdf, "rb") as f:
            pdf_bytes = f.read()
        msg = create_email_message(email, name, pdf_bytes, os.path.basename(out_pdf))
        sent = send_email_with_retry(msg)
        res["status"] = "sent" if sent else "failed"
        res["detail"] = "ok" if sent else "send_failed"
    except Exception as e:
        logging.exception("Error processing %s <%s>: %s", name, email, e)
        res["detail"] = str(e)
    finally:
        time.sleep(RATE_LIMIT_SLEEP)
        return res

def main():
    global FONT_PATH
    # Resolve font
    if not FONT_PATH:
        FONT_PATH = extract_ttf_from_zip(FONT_ZIP_PATH)
    if not FONT_PATH or not os.path.isfile(FONT_PATH):
        logging.error("No font (.ttf) found. Please provide a .ttf or correct FONT_ZIP_PATH.")
        return
    # Validate template
    if not os.path.isfile(TEMPLATE_PATH):
        logging.error("Template not found at %s", TEMPLATE_PATH)
        return
    # Read CSV
    if not os.path.isfile(CSV_PATH):
        logging.error("Participants CSV not found at %s", CSV_PATH)
        return
    df = pd.read_csv(CSV_PATH)
    if df.empty:
        logging.error("Participants CSV is empty.")
        return
    participants = df.to_dict(orient="records")
    logging.info("Processing %d participants", len(participants))

    results = []
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
        futures = {ex.submit(process_row, r, FONT_PATH): r for r in participants}
        for fut in as_completed(futures):
            results.append(fut.result())

    # write summary
    with open(SUMMARY_CSV, "w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=["name","email","status","detail"])
        writer.writeheader()
        for r in results:
            writer.writerow(r)
    logging.info("Done. Summary at %s", SUMMARY_CSV)

if __name__ == "__main__":
    main()
