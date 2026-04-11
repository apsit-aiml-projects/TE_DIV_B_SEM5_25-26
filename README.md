# 🖼️ Image to Text (OCR) Converter

A simple and efficient **Image to Text (OCR)** application that extracts text from images using Optical Character Recognition.

## 🚀 Features

* 📷 Upload image and extract text
* 🔍 Supports common formats (JPG, PNG, JPEG)
* ⚡ Fast and accurate text recognition
* 💻 Easy-to-use interface
* 🧠 Powered by OCR technology

## 🛠️ Tech Stack

* **Language:** Python
* **Libraries:** pytesseract, OpenCV, Pillow
* **OCR Engine:** Tesseract OCR

## 📂 Project Structure

```
image-to-text/
│── main.py
│── requirements.txt
│── README.md
│── images/
│── output/
```

## ⚙️ Installation

1. Clone the repository:

```bash
git clone https://github.com/your-username/image-to-text.git
cd image-to-text
```

2. Create virtual environment:

```bash
python -m venv venv
```

3. Activate virtual environment:

**Windows:**

```bash
venv\Scripts\activate
```

**Mac/Linux:**

```bash
source venv/bin/activate
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Install Tesseract OCR:

* Download from: https://github.com/tesseract-ocr/tesseract
* Add it to system PATH

## ▶️ Usage

Run the script:

```bash
python main.py
```

* Provide image path
* Extracted text will be displayed/saved


## 📸 Example

**Input:** Image with printed text
**Output:** Extracted readable text


## 🔐 Notes

* Do NOT upload `.env` or credential files
* Ensure Tesseract is properly installed
* Works best with clear, high-resolution images

## 📌 Future Improvements

* 🌐 Web interface (Flask/React)
* 🧾 PDF text extraction
* 🌍 Multi-language support
* 🤖 Handwriting recognition

## 👤 Author

Your Name
GitHub: https://github.com/your-username

