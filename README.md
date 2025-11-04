# 🏆 Certificate Automation System

![Python](https://img.shields.io/badge/Python-3.8+-blue)
![Pillow](https://img.shields.io/badge/Library-Pillow-green)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Status](https://img.shields.io/badge/Status-Active-brightgreen)

### Automate the creation of personalized certificates using Python 🧾✨

---

## 📌 Overview

This project automates generating certificates from a template image and a list of names.
It dynamically adjusts font size and text placement to ensure neat output.

Perfect for:
✅ Events  
✅ Workshops  
✅ Competitions  
✅ Internship Certificates  

---

## ✨ Features

- Auto-placement of names on the certificate template
- Dynamic font resizing based on name length
- Batch generation from CSV/TXT name list
- High-quality PDF export
- Customize font, positioning & formatting

---

## 📂 Project Structure

📁 Certificate-Automation
│-- certificate_template.png ← Template file
│-- font.ttf ← Font used for names
│-- names.csv / names.txt ← Names list
│-- generate_certificate.py ← Main script
│-- output/ ← Generated certificates
│-- assets/ ← (Optional) Screenshots
│-- README.md

---

## 🛠️ Installation

Install required libraries:

```bash
pip install Pillow pandas
▶️ How to Run
python generate_certificate.py


✅ Certificates will be saved in the output/ folder.

🔧 Configuration Options

You can edit these variables inside generate_certificate.py:

Setting	Purpose
NAME_Y_RATIO	Vertical positioning of text
NAME_MAX_WIDTH_RATIO	Adjusts font resizing limit
FONT_COLOR	Text color
FONT_SIZE	Initial font size
🖼️ Screenshot Previews

Replace with your actual images later

Template Preview	Sample Generated Certificate

	

Create inside project:

assets/template_preview.png
assets/sample_certificate.png

📝 Output Example
Certificate_Srikar_Reddy.pdf
Certificate_Akshay_Kumar.pdf
Certificate_John_Doe.pdf

🤝 Contributions

Contributions, feature suggestions, and improvements are welcome!
Fork ➜ Improve ➜ PR ✅

📄 License

Licensed under the MIT License.

✍️ Author

B. Srikar Reddy
📧 your.email@example.com

🔗 GitHub: https://github.com/yourusername

⭐ If you found this useful, please give a star on GitHub!

---

If you'd like, I can:

✅ Insert your **actual script code** into this README  
✅ Replace screenshot placeholders with real certificate images (once you upload them)  
✅ Prepare a **complete GitHub repository** for you with proper folder structure  
✅ Add more badges like Commit Activity, Issues, Forks, etc.

Would you like me to also **design the assets folder** and help you **publish this to GitHub**?
