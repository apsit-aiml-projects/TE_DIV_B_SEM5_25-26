import cv2
import pytesseract
import easyocr
import os
import numpy as np
from pdf2image import convert_from_path
import shutil
from tqdm import tqdm

# ------------------- CONFIG -------------------
LANGUAGES = "eng+fra+spa+ara+hin+mar+de"  # Added German

reader_engfra = easyocr.Reader(['en', 'fr', 'es', 'de'], gpu=False)  # Added 'de'
reader_deva   = easyocr.Reader(['hi', 'mr'], gpu=False)
reader_arabic = easyocr.Reader(['ar'], gpu=False)

# ------------------- IMAGE ENHANCEMENT -------------------
def enhance_image(img):
    if len(img.shape) == 3:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    else:
        gray = img.copy()

    if gray.shape[1] < 1000:
        gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)

    gray = cv2.medianBlur(gray, 3)
    gray = cv2.fastNlMeansDenoising(gray, h=30)

    thresh = cv2.adaptiveThreshold(
        gray, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31, 11
    )

    kernel = np.array([[0,-1,0],[-1,5,-1],[0,-1,0]])
    enhanced = cv2.filter2D(thresh, -1, kernel)

    return enhanced

# ------------------- OCR WRAPPER -------------------
def run_easyocr(img):
    texts = []
    texts.append(' '.join(reader_engfra.readtext(img, detail=0)).strip())
    texts.append(' '.join(reader_deva.readtext(img, detail=0)).strip())
    texts.append(' '.join(reader_arabic.readtext(img, detail=0)).strip())
    return max(texts, key=len, default="")

# ------------------- TABLE / LAYOUT EXTRACTION -------------------
def extract_table(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img.copy()
    scale = 20
    h_size = gray.shape[1]//scale
    v_size = gray.shape[0]//scale

    horizontal = cv2.dilate(
        cv2.erode(gray, cv2.getStructuringElement(cv2.MORPH_RECT,(h_size,1))),
        cv2.getStructuringElement(cv2.MORPH_RECT,(h_size,1))
    )
    vertical = cv2.dilate(
        cv2.erode(gray, cv2.getStructuringElement(cv2.MORPH_RECT,(1,v_size))),
        cv2.getStructuringElement(cv2.MORPH_RECT,(1,v_size))
    )

    mask = cv2.add(horizontal, vertical)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cells = []

    for cnt in contours:
        x,y,w,h = cv2.boundingRect(cnt)
        if w>50 and h>20:
            cell_img = img[y:y+h, x:x+w]
            t_text = pytesseract.image_to_string(cell_img, lang=LANGUAGES, config='--oem 3 --psm 6').strip()
            e_text = run_easyocr(cell_img)
            cells.append((y,x, t_text if len(t_text)>=len(e_text) else e_text))

    if not cells: return []

    cells = sorted(cells, key=lambda c: (c[0],c[1]))
    rows, current_row, last_y = [], [], None
    for y,x,text in cells:
        if last_y is None: last_y = y
        if abs(y - last_y) > 0.7 * h:
            rows.append(current_row); current_row=[]; last_y=y
        current_row.append(text)
    if current_row: rows.append(current_row)

    max_cols = max(len(r) for r in rows)
    for r in rows:
        while len(r) < max_cols: r.append('')
    return rows

# ------------------- TEXT EXTRACTION WITH LAYOUT + UNDERLINES -------------------
def extract_text(img):
    t_text_lines = []
    tsv_data = pytesseract.image_to_data(img, lang=LANGUAGES, config='--oem 3 --psm 6', output_type=pytesseract.Output.DICT)
    n_boxes = len(tsv_data['level'])
    current_y = -1
    current_line = []
    for i in range(n_boxes):
        text = tsv_data['text'][i].strip()
        conf = int(tsv_data['conf'][i])
        height = int(tsv_data['height'][i])
        if conf < 30 or not text:
            width = int(tsv_data['width'][i])
            text = '_' * max(1, width // 8)
        y = tsv_data['top'][i]
        if current_y == -1: current_y = y
        if abs(y - current_y) > 0.7 * height:
            t_text_lines.append(' '.join(current_line))
            current_line = []
            current_y = y
        current_line.append(text)
    if current_line:
        t_text_lines.append(' '.join(current_line))
    t_text = '\n'.join(t_text_lines)

    e_text = run_easyocr(img)
    return t_text if len(t_text) >= len(e_text) else e_text

# ------------------- MAIN OCR FUNCTION -------------------
def ocr_file(file_path, output_folder="output"):
    os.makedirs(output_folder, exist_ok=True)
    all_text = ""

    ext = file_path.lower().split('.')[-1]
    pages = []
    if ext == "pdf":
        pages = convert_from_path(file_path)
        total_pages = len(pages)
        shutil.copy(file_path, os.path.join(output_folder, os.path.basename(file_path)))  # Copy PDF input
        page_iter = tqdm(enumerate(pages, start=1), total=total_pages, desc="Processing PDF Pages", unit="page")
    else:
        pages = [cv2.imread(file_path)]
        shutil.copy(file_path, os.path.join(output_folder, os.path.basename(file_path)))  # Copy image input
        page_iter = tqdm(enumerate(pages, start=1), total=len(pages), desc="Processing Images", unit="image")

    for idx, page in page_iter:
        img = page if isinstance(page, np.ndarray) else cv2.cvtColor(np.array(page), cv2.COLOR_RGB2BGR)
        img = enhance_image(img)

        rows = extract_table(img)
        if rows:
            for r in rows:
                all_text += ' | '.join(r) + "\n"
            all_text += "\n"
        else:
            text = extract_text(img)
            all_text += text + "\n"

        print(f"[INFO] Finished page {idx} of {len(pages)}")

    base_name = os.path.splitext(os.path.basename(file_path))[0]
    with open(os.path.join(output_folder, f"{base_name}_final.txt"), 'w', encoding='utf-8') as f:
        f.write(all_text.strip())
    print(f"[INFO] Saved text: {base_name}_final.txt")

# ------------------- CLEAN PATH -------------------
def clean_path(path):
    return os.path.normpath(path.strip().strip('"').strip("'"))

#  ------------------- MAIN -------------------
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="OCR: Multilingual Handwritten + Printed + PDF/Image (layout + underlines, TXT only, German included)")
    parser.add_argument("-i", "--image", help="Single image/PDF path")
    args = parser.parse_args()
    if args.image:
        ocr_file(clean_path(args.image))
    else:
        path = input("Enter the image or PDF path: ").strip()
        ocr_file(clean_path(path))
