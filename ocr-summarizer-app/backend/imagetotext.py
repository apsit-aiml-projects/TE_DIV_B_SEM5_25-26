# imagetotext.py (updated)

import requests
import base64
import os
from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx2pdf import convert

API_KEY = ""

def extract_text_from_image(image_path):
    with open(image_path, "rb") as img_file:
        img_data = base64.b64encode(img_file.read()).decode()

    url = f"https://vision.googleapis.com/v1/images:annotate?key={API_KEY}"
    payload = {
        "requests": [
            {
                "image": {"content": img_data},
                "features": [{"type": "DOCUMENT_TEXT_DETECTION"}]
            }
        ]
    }

    response = requests.post(url, json=payload)
    result = response.json()

    full_text = ""
    if "responses" in result and len(result["responses"]) > 0:
        annotation = result["responses"][0].get("fullTextAnnotation", {})
        full_text = annotation.get("text", "")
    return full_text