"""
Standalone Translator
- Can be called by summarizer_final.py or run manually.
- Supports: Google, Azure, DeepL APIs.
- Default: DeepL Free API
- Usage (auto from summarizer): python translator.py <input_file> <source_lang> <target_lang>
"""

import logging
import os
from typing import List
from pathlib import Path
from tqdm import tqdm
from time import sleep

# -------------------- Setup Cache --------------------
os.environ["TRANSFORMERS_CACHE"] = r"D:\huggingface_cache"
os.environ["HF_HOME"] = r"D:\huggingface_cache"
os.environ["HF_DATASETS_CACHE"] = r"D:\huggingface_cache"

logger = logging.getLogger(__name__)

# ================== GOOGLE TRANSLATE ==================
class GoogleTranslator:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.supported_langs = ["en", "fr", "es", "de", "hi", "mr", "ar"]
        
    def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        try:
            from google.cloud import translate_v2
            client = translate_v2.Client(api_key=self.api_key)
            result = client.translate_text(
                text,
                source_language=source_lang,
                target_language=target_lang
            )
            return result['translatedText']
        except Exception as e:
            logger.error(f"Google Translate error: {e}")
            print(f"[ERROR] Translation failed: {e}")
            return text

    def translate_chunks(self, text: str, source_lang: str, target_lang: str, chunk_size: int = 5000) -> str:
        if source_lang == target_lang:
            return text
        parts = [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]
        results = []
        for part in tqdm(parts, desc=f"Translating {source_lang}->{target_lang}", unit="chunk"):
            results.append(self.translate(part, source_lang, target_lang))
            sleep(0.1)
        return " ".join(results)

# ================== AZURE TRANSLATOR ==================
class AzureTranslator:
    def __init__(self, api_key: str, endpoint: str = "https://api.cognitive.microsofttranslator.com"):
        self.api_key = api_key
        self.endpoint = endpoint
        
    def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        try:
            import requests
            headers = {
                'Ocp-Apim-Subscription-Key': self.api_key,
                'Content-type': 'application/json'
            }
            params = {'api-version': '3.0', 'from': source_lang, 'to': target_lang}
            body = [{'text': text}]
            response = requests.post(f"{self.endpoint}/translate", params=params, headers=headers, json=body)
            response.raise_for_status()
            result = response.json()
            return result[0]['translations'][0]['text']
        except Exception as e:
            logger.error(f"Azure Translator error: {e}")
            print(f"[ERROR] Translation failed: {e}")
            return text

    def translate_chunks(self, text: str, source_lang: str, target_lang: str, chunk_size: int = 5000) -> str:
        if source_lang == target_lang:
            return text
        parts = [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]
        results = []
        for part in tqdm(parts, desc=f"Translating {source_lang}->{target_lang}", unit="chunk"):
            results.append(self.translate(part, source_lang, target_lang))
            sleep(0.5)
        return " ".join(results)

# ================== DEEPL TRANSLATOR ==================
class DeepLTranslator:
    def __init__(self, api_key: str, free_api: bool = True):
        self.api_key = api_key
        self.free_api = free_api
        self.endpoint = "https://api-free.deepl.com/v2" if free_api else "https://api.deepl.com/v2"
        
    def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        try:
            import requests
            headers = {"Authorization": f"DeepL-Auth-Key {self.api_key}"}
            data = {"text": text, "source_lang": source_lang.upper(), "target_lang": target_lang.upper()}
            response = requests.post(f"{self.endpoint}/translate", headers=headers, data=data)
            response.raise_for_status()
            result = response.json()
            return result['translations'][0]['text']
        except Exception as e:
            logger.error(f"DeepL Translator error: {e}")
            print(f"[ERROR] Translation failed: {e}")
            return text

    def translate_chunks(self, text: str, source_lang: str, target_lang: str, chunk_size: int = 50000) -> str:
        if source_lang.upper() == target_lang.upper():
            return text
        parts = [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]
        results = []
        for part in tqdm(parts, desc=f"Translating {source_lang}->{target_lang}", unit="chunk"):
            results.append(self.translate(part, source_lang, target_lang))
            sleep(0.2)
        return " ".join(results)

# ================== FACTORY ==================
class TranslatorFactory:
    @staticmethod
    def create_translator(service: str, api_key: str, **kwargs):
        service = service.lower()
        if service == "google":
            return GoogleTranslator(api_key)
        elif service == "azure":
            endpoint = kwargs.get("endpoint", "https://api.cognitive.microsofttranslator.com")
            return AzureTranslator(api_key, endpoint)
        elif service == "deepl":
            free_api = kwargs.get("free_api", True)
            return DeepLTranslator(api_key, free_api)
        else:
            raise ValueError(f"Unknown service: {service}")

# ================== EXECUTION ==================
if __name__ == "__main__":
    import sys
    if len(sys.argv) < 4:
        print("Usage: python translator.py <input_file> <source_lang> <target_lang>")
        sys.exit(1)

    input_file = Path(sys.argv[1])
    source_lang = sys.argv[2]
    target_lang = sys.argv[3]

    if not input_file.exists():
        print(f"[ERROR] Input file not found: {input_file}")
        sys.exit(1)

    with open(input_file, "r", encoding="utf-8") as f:
        text = f.read()

    # Default: DeepL Free Tier
    translator = TranslatorFactory.create_translator("deepl", "YOUR_DEEPL_API_KEY", free_api=True)
    print(f"[INFO] Translating {input_file.name} from {source_lang} → {target_lang}...")

    translated = translator.translate_chunks(text, source_lang, target_lang)

    output_path = input_file.parent / f"{input_file.stem}_translated_{target_lang}.txt"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(translated)

    print(f"[SUCCESS] Translation saved to: {output_path}")
