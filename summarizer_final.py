"""
Multilingual Summarizer (Translation Removed)
- Summarizes input text in original language.
- Detects source language automatically.
- Model cache: D:\huggingface_cache
- Output: D:\imgtotext - Copy\output
"""

import os
import sys
import logging
from pathlib import Path
from time import sleep
from typing import List
from tqdm import tqdm
from langdetect import detect, DetectorFactory

# -------------------- Setup --------------------
DetectorFactory.seed = 0
os.environ["TRANSFORMERS_CACHE"] = r"D:\huggingface_cache"

try:
    from transformers import pipeline
except Exception:
    print("Missing dependencies. Install them with:")
    print("pip install transformers torch tqdm langdetect")
    sys.exit(1)

# -------------------- Config --------------------
OUTPUT_DIR = Path(r"D:\imgtotext")
OUTPUT_OUTPUT_DIR = Path(r"D:\imgtotext - Copy\output")
LOG_FILE = OUTPUT_DIR / "summarization_log.txt"
INPUT_FILE = r"D:\imgtotext - Copy\output\IPv4 vs IPv6_final.txt"

SUM_MODEL_NAME = "csebuetnlp/mT5_multilingual_XLSum"
CHUNK_CHAR = 1800
OVERLAP_CHAR = 200
PIPELINE_PARAMS = {"max_length": 150, "min_length": 40, "do_sample": False}

if not OUTPUT_DIR.exists():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=str(LOG_FILE),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# -------------------- Helper functions --------------------
def chunk_text(text: str, chunk_size: int = CHUNK_CHAR, overlap: int = OVERLAP_CHAR) -> List[str]:
    text = text.strip()
    if len(text) <= chunk_size:
        return [text]
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end].strip())
        start = end - overlap
    return chunks

def safe_write(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

def get_next_summary_filename(output_dir: Path) -> Path:
    counter = 1
    while True:
        filename = output_dir / f"summary{counter}.txt"
        if not filename.exists():
            return filename
        counter += 1

OUTPUT_FILE = get_next_summary_filename(OUTPUT_OUTPUT_DIR)

# -------------------- Pipelines --------------------
def build_pipeline(model_name: str, task: str):
    logger.info(f"Loading {task} with model {model_name}")
    print(f"[INFO] Loading model: {model_name}")
    pipe = pipeline(task, model=model_name, tokenizer=model_name, device=-1, cache_dir=r"D:\huggingface_cache")
    return pipe

# -------------------- Summarization --------------------
def summarize_text(summarizer, text: str) -> str:
    chunks = chunk_text(text)
    partial_summaries = []

    for i, chunk in enumerate(tqdm(chunks, desc="Summarizing chunks", unit="chunk")):
        try:
            out = summarizer(chunk, **PIPELINE_PARAMS)
            partial_summaries.append(out[0]["summary_text"].strip())
            sleep(0.2)
        except Exception as e:
            fallback = chunk[:200].rsplit(" ", 1)[0] + "..."
            partial_summaries.append(fallback)
            logger.error(f"Error summarizing chunk {i+1}: {e}")

    if len(partial_summaries) == 1:
        final = partial_summaries[0]
    else:
        combined = "\n\n".join(partial_summaries)
        try:
            final_out = summarizer(combined, **PIPELINE_PARAMS)
            final = final_out[0]["summary_text"].strip()
        except Exception as e:
            final = combined
            logger.error(f"Final summarization failed: {e}")

    return " ".join(final.split())

# -------------------- Main --------------------
def main():
    print("=== Multilingual Text Summarizer ===")

    if not os.path.exists(INPUT_FILE):
        print(f"[ERROR] Input file not found: {INPUT_FILE}")
        return

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        input_text = f.read()

    summarizer = build_pipeline(SUM_MODEL_NAME, "summarization")
    final_summary = summarize_text(summarizer, input_text)

    detected_lang = detect(final_summary)
    print(f"[INFO] Detected source language: {detected_lang}")

    output_text = (
        "=== Summary ===\n\n"
        + final_summary
        + f"\n\nDetected Language: {detected_lang}"
        + "\n\n-- Success --"
    )

    safe_write(OUTPUT_FILE, output_text)
    print(f"[SUCCESS] Summary file saved: {OUTPUT_FILE}")
    print("\n--- Summary Preview ---\n")
    print(final_summary[:1000])
    print("\n---------------------------------\n")

# -------------------- Run --------------------
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[ABORTED] Execution interrupted.")
        sys.exit(1)
    except Exception as e:
        print(f"[ERROR] Unexpected error: {e}")
        logger.error(f"Unexpected error: {e}", exc_info=True)
        sys.exit(2)