import requests
import base64
import os
from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx2pdf import convert

API_KEY = ""  # Replace with your key
url = f"https://vision.googleapis.com/v1/images:annotate?key={API_KEY}"

image_path = r"C:\Users\Harsh\Pictures\Screenshots\Screenshot (885).png"

# ---- Encode image ----
with open(image_path, "rb") as img_file:
    img_data = base64.b64encode(img_file.read()).decode()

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

# ---- Output folder ----
output_folder = "OCR_Outputs"
os.makedirs(output_folder, exist_ok=True)

# ---- Determine next available output number ----
output_number = 1
while os.path.exists(os.path.join(output_folder, f"output{output_number}.docx")):
    output_number += 1

docx_path = os.path.join(output_folder, f"output{output_number}.docx")
pdf_path = os.path.join(output_folder, f"output{output_number}.pdf")

# ---- Create DOCX ----
doc = Document()
doc.add_heading(f"OCR Output #{output_number}", 0)
doc.add_picture(image_path, width=Inches(5))
doc.add_paragraph("\nExtracted Text Below:\n")

# ---- Function to merge block lines into paragraphs ----
def merge_block_lines(block):
    lines = []
    for paragraph in block.get("paragraphs", []):
        line_text = ""
        for word in paragraph.get("words", []):
            symbols = [s.get("text", "") for s in word.get("symbols", [])]
            line_text += "".join(symbols) + " "
        if line_text.strip():
            lines.append(line_text.strip())
    # Merge all lines of the block into a single paragraph
    if lines:
        return " ".join(lines)
    return ""

# ---- Function to process pages ----
def process_pages(pages, doc):
    for page in pages:
        for block in page.get("blocks", []):
            merged_paragraph = merge_block_lines(block)
            if not merged_paragraph:
                continue

            # Simple heuristic: if block has multiple lines and roughly equal lengths → table
            num_lines = len(block.get("paragraphs", []))
            if num_lines > 1:
                lengths = [sum(len(s.get("text", "")) for w in p.get("words", []) for s in w.get("symbols", [])) 
                           for p in block.get("paragraphs", [])]
                avg_length = sum(lengths)/len(lengths) if lengths else 0
                if all(0.5*avg_length <= l <= 1.5*avg_length for l in lengths):
                    # Create a table with one column per block line
                    table = doc.add_table(rows=num_lines, cols=1)
                    table.style = "Table Grid"
                    for i, p in enumerate(block.get("paragraphs", [])):
                        line_text = ""
                        for word in p.get("words", []):
                            symbols = [s.get("text", "") for s in word.get("symbols", [])]
                            line_text += "".join(symbols) + " "
                        table.cell(i,0).text = line_text.strip()
                    continue

            # Otherwise, add as paragraph
            para = doc.add_paragraph(merged_paragraph)
            para.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT

# ---- Process OCR result ----
if "responses" in result and len(result["responses"]) > 0:
    pages = result["responses"][0].get("fullTextAnnotation", {}).get("pages", [])
    if pages:
        process_pages(pages, doc)
    else:
        doc.add_paragraph("No text detected in the image.")
else:
    doc.add_paragraph("Error or invalid response:")
    doc.add_paragraph(str(result))

# ---- Save DOCX ----
doc.save(docx_path)
print(f"✅ DOCX saved: {docx_path}")

# ---- Convert to PDF ----
convert(docx_path, pdf_path)
print(f"✅ PDF saved: {pdf_path}")
