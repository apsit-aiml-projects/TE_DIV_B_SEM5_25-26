# app.py
import os
import tempfile
import base64
import requests
from flask import Flask, request, send_file, jsonify
from werkzeug.utils import secure_filename
from docx import Document
from docx2pdf import convert
from flask_cors import CORS
import fitz  # PyMuPDF
from langdetect import detect, LangDetectException

# Google Auth for Translation API
from google.auth.transport.requests import Request
from google.oauth2 import service_account

# Import your summarizer
from test_summarizer import CustomSummarizer

# Google Vision API
API_KEY = ""
VISION_URL = f"https://vision.googleapis.com/v1/images:annotate?key={API_KEY}"  # No extra spaces

# Language mapping
LANGUAGE_MAP = {
    "english": "en",
    "french": "fr",
    "spanish": "es",
    "german": "de",
    "hindi": "hi",
    "marathi": "mr",
    "arabic": "ar"
}

app = Flask(__name__)
CORS(app)
summarizer = CustomSummarizer()

def is_english(text):
    if not text.strip():
        return True
    try:
        return detect(text) == 'en'
    except LangDetectException:
        return True  # fallback to English

def extract_text_from_image(image_path):
    try:
        with open(image_path, "rb") as img_file:
            img_data = base64.b64encode(img_file.read()).decode()

        payload = {
            "requests": [{
                "image": {"content": img_data},
                "features": [{"type": "DOCUMENT_TEXT_DETECTION"}]
            }]
        }

        response = requests.post(VISION_URL, json=payload, timeout=30)
        result = response.json()

        if "responses" not in result or not result["responses"]:
            return "Error: No response from OCR service."

        full_text = result["responses"][0].get("fullTextAnnotation", {}).get("text", "")
        return full_text.strip() if full_text else "No text detected in image."
    except Exception as e:
        return f"OCR Error: {str(e)}"

def extract_text_from_pdf(pdf_path):
    try:
        doc = fitz.open(pdf_path)
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        if len(text.strip()) > 50:
            return text.strip()
        # If minimal text, treat as scanned PDF → OCR first page
        doc = fitz.open(pdf_path)
        page = doc.load_page(0)
        pix = page.get_pixmap(dpi=150)
        img_data = pix.tobytes("png")
        with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp_img:
            tmp_img.write(img_data)
            tmp_img_path = tmp_img.name
        doc.close()
        text = extract_text_from_image(tmp_img_path)
        os.unlink(tmp_img_path)
        return text
    except Exception as e:
        return f"PDF Error: {str(e)}"

def translate_text(text, target_lang):
    """Translate using Google Translate API with service account"""
    if not text.strip():
        return text
    # Skip translation if target is same as source (heuristic)
    if target_lang == "en" and is_english(text):
        return text

    try:
        creds = service_account.Credentials.from_service_account_file(
            'google-credentials.json',
            scopes=['https://www.googleapis.com/auth/cloud-platform']  # No extra spaces
        )
        creds.refresh(Request())
        access_token = creds.token

        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }
        payload = {
            "q": text,
            "target": target_lang
        }
        response = requests.post(
            "https://translation.googleapis.com/language/translate/v2",  # No extra spaces
            headers=headers,
            json=payload,
            timeout=10
        )
        data = response.json()
        
        if "data" in data and "translations" in data["data"]:
            return data["data"]["translations"][0]["translatedText"]
        else:
            error_msg = data.get("error", {}).get("message", "Unknown error")
            return f"[Translation failed: {error_msg}]"
    except Exception as e:
        return f"[Translation error: {str(e)}]"

@app.route('/summarize', methods=['POST'])
def summarize():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400

    output_format = request.form.get('format', 'docx')
    summary_ratio = float(request.form.get('ratio', 0.3))
    translate_to = request.form.get('translate_to', '').lower()
    
    target_lang = LANGUAGE_MAP.get(translate_to)
    if translate_to and not target_lang:
        return jsonify({"error": f"Unsupported language: {translate_to}"}), 400

    filename = secure_filename(file.filename)
    ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else 'bin'
    allowed = {'png', 'jpg', 'jpeg', 'bmp', 'pdf'}
    if ext not in allowed:
        return jsonify({"error": "Only PNG, JPG, and PDF allowed"}), 400

    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{ext}") as tmp:
        file.save(tmp.name)
        tmp_path = tmp.name

    try:
        # Step 1: Extract raw text
        if ext == 'pdf':
            raw_text = extract_text_from_pdf(tmp_path)
        else:
            raw_text = extract_text_from_image(tmp_path)

        if raw_text.startswith(("Error", "OCR Error", "PDF Error", "No text")):
            return jsonify({"error": raw_text}), 400

        # Step 2: Translate raw text to English if needed
        english_text = raw_text
        if not is_english(raw_text):
            english_text = translate_text(raw_text, "en")
            if english_text.startswith("[Translation"):
                return jsonify({"error": f"Failed to translate document to English: {english_text}"}), 400

        # Step 3: Summarize the English text
        summary = summarizer.generate_summary(english_text, summary_ratio=summary_ratio)

        # Step 4: Translate summary to target language (if not English)
        translated_summary = None
        if target_lang and target_lang != "en":
            translated_summary = translate_text(summary, target_lang)
            if translated_summary.startswith("[Translation"):
                return jsonify({"error": translated_summary}), 400

        # Step 5: Generate DOCX
        doc = Document()
        doc.add_heading("OCR + Summary Report", 0)
        doc.add_paragraph("Original Extracted Text:")
        doc.add_paragraph(raw_text)
        
        if not is_english(raw_text):
            doc.add_paragraph("\n\nEnglish Translation (for summarization):")
            doc.add_paragraph(english_text)
        
        doc.add_paragraph("\n\nSummary (English):")
        doc.add_paragraph(summary)
        
        if translated_summary:
            lang_name = translate_to.capitalize()
            doc.add_paragraph(f"\n\nTranslated Summary ({lang_name}):")
            doc.add_paragraph(translated_summary)

        # Save DOCX
        with tempfile.NamedTemporaryFile(delete=False, suffix=".docx") as docx_file:
            doc.save(docx_file.name)
            docx_path = docx_file.name

        # Convert to PDF if needed
        if output_format == 'pdf':
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as pdf_file:
                pdf_path = pdf_file.name
            convert(docx_path, pdf_path)
            os.unlink(docx_path)
            return send_file(pdf_path, as_attachment=True, download_name="summary.pdf")
        else:
            return send_file(docx_path, as_attachment=True, download_name="summary.docx")

    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)

@app.route('/test-translate', methods=['GET'])
def test_translate():
    from datetime import datetime
    result = translate_text("Hello world", "hi")
    return f"Translation test at {datetime.now()}:\n{result}"

@app.route('/test-credentials', methods=['GET'])
def test_credentials():
    try:
        creds = service_account.Credentials.from_service_account_file(
            'google-credentials.json',
            scopes=['https://www.googleapis.com/auth/cloud-platform']
        )
        creds.refresh(Request())
        return f"✅ Credentials valid! Email: {creds.service_account_email}"
    except Exception as e:
        return f"❌ Credential error: {str(e)}"

@app.route('/health', methods=['GET'])
def health():
    return {"status": "OK"}

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)