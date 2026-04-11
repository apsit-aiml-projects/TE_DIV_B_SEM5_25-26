import os
import shutil
import pandas as pd
from glob import glob

# --- Paths to your dataset ---
dataset_folder = r"D:\imgtotext\Dataset"
train_images = os.path.join(dataset_folder, "train_v2")
val_images = os.path.join(dataset_folder, "validation_v2")
test_images = os.path.join(dataset_folder, "test_v2")  # optional, for evaluation

train_csv = os.path.join(dataset_folder, "written_name_train_v2.csv")
val_csv = os.path.join(dataset_folder, "written_name_validation_v2.csv")
test_csv = os.path.join(dataset_folder, "written_name_test_v2.csv")  # optional

# --- Output folder for EasyOCR training ---
training_folder = r"D:\imgtotext\handwriting_training"
os.makedirs(os.path.join(training_folder, "images"), exist_ok=True)

labels_file = os.path.join(training_folder, "labels.txt")
trained_model_dir = r"D:\imgtotext\handwriting_model"

# --- Prepare folder for EasyOCR training ---
def prepare_easyocr_folder(image_folder, csv_file):
    df = pd.read_csv(csv_file)
    entries = []
    for _, row in df.iterrows():
        img_name = row['FILENAME']       # matches your CSV column
        text = str(row['IDENTITY'])      # matches your CSV column
        
        # Search recursively in subfolders
        matched_files = glob(os.path.join(image_folder, '**', img_name), recursive=True)
        if not matched_files:
            print(f"[WARNING] File not found: {img_name}")
            continue
        
        src_img = matched_files[0]
        dst_img = os.path.join(training_folder, "images", os.path.basename(src_img))
        shutil.copy(src_img, dst_img)
        entries.append(f"{os.path.basename(src_img)}\t{text}")
    return entries

# --- Prepare training labels ---
labels = prepare_easyocr_folder(train_images, train_csv)
labels += prepare_easyocr_folder(val_images, val_csv)

# Write labels.txt for EasyOCR
with open(labels_file, "w", encoding="utf-8") as f:
    for line in labels:
        f.write(line + "\n")

print(f"[INFO] Prepared {len(labels)} training samples in {training_folder}")

# --- Print training command for GPU ---
train_command = f"""
python train_recognizer.py \
--train_folder "{os.path.join(training_folder,'images')}" \
--train_file "{labels_file}" \
--model_dir "{trained_model_dir}" \
--lang en \
--gpu 0 \
--epochs 10 \
--batch_size 32
"""

print("[INFO] Run the following command in your terminal to start training:")
print(train_command)
