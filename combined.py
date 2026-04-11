import requests
import base64
import os
import re
from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx2pdf import convert
from collections import Counter, defaultdict

# -----------------------------
# -------- OCR SECTION --------
# -----------------------------
API_KEY = ""  # Replace with your key
url = f"https://vision.googleapis.com/v1/images:annotate?key={API_KEY}"

image_path = r"C:\Users\Harsh\Pictures\Screenshots\Screenshot (885).png"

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

output_folder = "OCR_Outputs"
os.makedirs(output_folder, exist_ok=True)

output_number = 1
while os.path.exists(os.path.join(output_folder, f"output{output_number}.docx")):
    output_number += 1

docx_path = os.path.join(output_folder, f"output{output_number}.docx")
pdf_path = os.path.join(output_folder, f"output{output_number}.pdf")

doc = Document()
doc.add_heading(f"OCR Output #{output_number}", 0)
doc.add_picture(image_path, width=Inches(5))
doc.add_paragraph("\nExtracted Text Below:\n")

def merge_block_lines(block):
    lines = []
    for paragraph in block.get("paragraphs", []):
        line_text = ""
        for word in paragraph.get("words", []):
            symbols = [s.get("text", "") for s in word.get("symbols", [])]
            line_text += "".join(symbols) + " "
        if line_text.strip():
            lines.append(line_text.strip())
    return " ".join(lines) if lines else ""

def process_pages(pages, doc):
    for page in pages:
        for block in page.get("blocks", []):
            merged_paragraph = merge_block_lines(block)
            if not merged_paragraph:
                continue
            # Skip headers or academic lines
            if re.search(r'(university|academic|approved by|aicte|header|submission|assignment)', merged_paragraph, re.I):
                continue
            para = doc.add_paragraph(merged_paragraph)
            para.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT

if "responses" in result and len(result["responses"]) > 0:
    pages = result["responses"][0].get("fullTextAnnotation", {}).get("pages", [])
    if pages:
        process_pages(pages, doc)
        extracted_text = result["responses"][0].get("fullTextAnnotation", {}).get("text", "")
        # Fix hyphenation, typos, minor corrections
        corrections = {
            r'dyna- mic':'dynamic',
            r'fullfledged':'full-fledged',
            r'Couch DB':'CouchDB',
            r'Mongo DB':'MongoDB',
            r'Java Script':'JavaScript',
            r'When Jaya':'When Java'
        }
        for k,v in corrections.items():
            extracted_text = re.sub(k, v, extracted_text, flags=re.I)
    else:
        doc.add_paragraph("No text detected in the image.")
        extracted_text = ""
else:
    doc.add_paragraph("Error or invalid response:")
    doc.add_paragraph(str(result))
    extracted_text = ""

doc.save(docx_path)
convert(docx_path, pdf_path)
print(f"✅ OCR DOCX saved: {docx_path}")
print(f"✅ OCR PDF saved: {pdf_path}")

# -----------------------------
# ---- SUMMARIZER SECTION ----
# -----------------------------
class CustomSummarizer:
    def __init__(self):
        self.stop_words = { 'a','about','above','after','again','against','all','am','an','and','any','are','as','at','be','because','been','before','being','below','between','both','but','by','can','could','did','do','does','doing','down','during','each','few','for','from','further','had','has','have','having','he','her','here','hers','herself','him','himself','his','how','i','if','in','into','is','it','its','itself','just','me','might','more','most','must','my','myself','no','nor','not','of','off','on','once','only','or','other','our','ours','ourselves','out','over','own','same','should','so','some','such','than','that','the','their','theirs','them','themselves','then','there','these','they','this','those','through','to','too','under','until','up','very','was','we','were','what','when','where','which','while','who','whom','why','with','you','your','yours','yourself','yourselves','would','also','however','therefore','thus','hence','moreover','furthermore','besides','instead','rather','quite','still','already','yet','else','even'}
        self.importance_keywords = { 'important','significant','critical','essential','crucial','major','primary','key','main','principal','prominent','notable','remarkable','outstanding','exceptional','unique','novel','breakthrough','discovery','innovation','revolution','success','achievement','victory','triumph','solution','problem','challenge','issue','concern','matter','topic'}
        self.sentence_starters = {'the study','research shows','evidence suggests','according to','therefore','as a result','consequently','furthermore','moreover','however','on the other hand','in conclusion','ultimately','finally','notably','importantly','significantly','recently','has been','was','is','are','have','scientists','researchers'}

    def clean_text(self,text):
        text = re.sub(r'\s+',' ',text).strip()
        text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\'\"]','',text)
        # Remove incomplete list lines or headers
        text = re.sub(r'\d+\.\s*$', '', text)
        text = re.sub(r'features of javascript', '', text, flags=re.I)
        # Fix hyphens/dashes
        text = re.sub(r'(\w+)-\s*(\w+)', r'\1\2', text)
        return text

    def tokenize_sentences(self,text):
        text = re.sub(r'(?<=[.!?])\s+(?=[A-Z])','|||',text)
        sentences = [s.strip() for s in text.split('|||') if s.strip()]
        return sentences

    def tokenize_words(self,text):
        text = text.lower()
        text = re.sub(r'[^\w\s]',' ',text)
        return text.split()

    def calculate_word_frequencies(self,sentences):
        word_freq = Counter()
        total_words = 0
        for sentence in sentences:
            words = self.tokenize_words(sentence)
            for word in words:
                if word not in self.stop_words and len(word) > 2:
                    word_freq[word]+=1
                    total_words+=1
        if total_words>0:
            for word in word_freq:
                word_freq[word]/=total_words
        return word_freq

    def calculate_sentence_scores(self,sentences,word_freq):
        sentence_scores={}
        for idx,sentence in enumerate(sentences):
            words=self.tokenize_words(sentence)
            word_freq_score=sum(word_freq.get(w,0) for w in words)
            if len(words)>0:
                word_freq_score/=len(words)
            position_score=1/(idx+1)*0.1
            length_score=min(len(words),30)/30
            importance_score=sum(0.5 for kw in self.importance_keywords if kw in sentence.lower())
            starter_score=0
            for starter in self.sentence_starters:
                if sentence.lower().startswith(starter.lower()):
                    starter_score=0.3
                    break
            total_score=(word_freq_score*0.4+position_score*0.2+length_score*0.15+importance_score*0.15+starter_score*0.1)
            sentence_scores[idx]=total_score
        return sentence_scores

    def calculate_sentence_similarity(self,sentences):
        sim_matrix=defaultdict(lambda:defaultdict(float))
        for i in range(len(sentences)):
            for j in range(len(sentences)):
                if i!=j:
                    words_i={w for w in self.tokenize_words(sentences[i]) if w not in self.stop_words}
                    words_j={w for w in self.tokenize_words(sentences[j]) if w not in self.stop_words}
                    if len(words_i|words_j)>0:
                        sim_matrix[i][j]=len(words_i & words_j)/len(words_i | words_j)
        return sim_matrix

    def apply_redundancy_filtering(self,sentence_scores,similarity_matrix,redundancy_threshold=0.5):
        sorted_sentences=sorted(sentence_scores.items(),key=lambda x:x[1],reverse=True)
        selected_indices=set()
        for idx,_ in sorted_sentences:
            if all(similarity_matrix[idx][sel]<=redundancy_threshold for sel in selected_indices):
                selected_indices.add(idx)
        return selected_indices

    def filter_rhetorical_questions(self,sentences):
        filtered=[]
        rhetorical_patterns = [
            r'^what is .*', r'^who is .*', r'^why .*', r'^how .*', r'^when .*', r'^where .*', r'^which .*'
        ]
        for s in sentences:
            lower_s = s.lower()
            if any(re.match(pat, lower_s) for pat in rhetorical_patterns):
                continue
            if s.strip().endswith('?'):
                continue
            filtered.append(s)
        return filtered

    def merge_repeated_ideas(self,sentences):
        merged=[]
        skip=set()
        for i,s in enumerate(sentences):
            if i in skip:
                continue
            for j in range(i+1,len(sentences)):
                if s.lower() in sentences[j].lower() or sentences[j].lower() in s.lower():
                    s = s.strip() + " " + sentences[j].strip()
                    skip.add(j)
            merged.append(s)
        return merged

    def smooth_features_list(self,text):
        text = re.sub(r'\d+\.\s*([A-Z])', r'\1', text)
        text = re.sub(r'\n+', ' ', text)
        return text

    def finalize_text(self,text):
        # Fix spacing around punctuation and remove repeated hyphens/dashes
        text = re.sub(r'\s+([.,!?;:])', r'\1', text)
        text = re.sub(r'\s{2,}', ' ', text)
        text = re.sub(r'-+', '-', text)
        text = re.sub(r'\s+-\s+', ' ', text)
        return text.strip()

    def generate_summary(self,text,summary_ratio=0.5,redundancy_threshold=0.5):
        text=self.clean_text(text)
        text=self.smooth_features_list(text)
        if not text or len(text.strip())<50:
            return "Text too short to summarize."
        sentences=self.tokenize_sentences(text)
        sentences=self.filter_rhetorical_questions(sentences)
        sentences=self.merge_repeated_ideas(sentences)
        if len(sentences)<2:
            return self.finalize_text(text)
        word_freq=self.calculate_word_frequencies(sentences)
        sentence_scores=self.calculate_sentence_scores(sentences,word_freq)
        sim_matrix=self.calculate_sentence_similarity(sentences)
        top_indices=self.apply_redundancy_filtering(sentence_scores,sim_matrix,redundancy_threshold)
        num_sentences=max(1,int(len(sentences)*summary_ratio))
        if len(top_indices)>num_sentences:
            top_indices=set(sorted(top_indices,key=lambda x:sentence_scores[x],reverse=True)[:num_sentences])
        sorted_indices=sorted(top_indices)

        paragraphs=[]
        temp_para=[]
        for i,idx in enumerate(sorted_indices,1):
            temp_para.append(sentences[idx])
            if i%3==0:
                paragraphs.append(" ".join(temp_para))
                temp_para=[]
        if temp_para:
            paragraphs.append(" ".join(temp_para))
        summary="\n\n".join(paragraphs)
        return self.finalize_text(summary)

    def get_key_statistics(self,text):
        sentences=self.tokenize_sentences(self.clean_text(text))
        words=self.tokenize_words(text)
        words_no_stop=[w for w in words if w not in self.stop_words]
        return {
            'total_sentences':len(sentences),
            'total_words':len(words),
            'unique_words':len(set(words_no_stop)),
            'avg_words_per_sentence':len(words)/len(sentences) if sentences else 0,
            'shortest_sentence':min(len(s.split()) for s in sentences) if sentences else 0,
            'longest_sentence':max(len(s.split()) for s in sentences) if sentences else 0
        }

    def get_top_keywords(self,text,num_keywords=10):
        sentences=self.tokenize_sentences(self.clean_text(text))
        word_freq=self.calculate_word_frequencies(sentences)
        return [(word,round(freq*100,2)) for word,freq in word_freq.most_common(num_keywords)]

# -----------------------------
# ---- RUN SUMMARIZER ----
# -----------------------------
if extracted_text.strip():
    summarizer = CustomSummarizer()
    try:
        ratio = float(input("Enter summary ratio (0.1 - 1.0): "))
        if ratio<=0 or ratio>1:
            ratio=0.5
    except:
        ratio=0.5

    save_choice=input("Save summary as (docx/pdf/both/none)? ").lower().strip()
    if save_choice not in ['docx','pdf','both','none']:
        save_choice='both'

    print("\n" + "="*60)
    print("✅ Extracted Text Summary & Keywords")
    print("="*60)

    stats=summarizer.get_key_statistics(extracted_text)
    print(f"\nText Statistics: {stats['total_sentences']} sentences, {stats['total_words']} words, {stats['unique_words']} unique words")

    summary=summarizer.generate_summary(extracted_text,summary_ratio=ratio)
    print(f"\nGenerated Summary:\n{summary}")

    keywords=summarizer.get_top_keywords(extracted_text, num_keywords=10)
    print(f"\nTop Keywords:")
    for word,freq in keywords:
        print(f"  - {word}: {freq}%")

    if save_choice in ['docx','both']:
        doc.add_page_break()
        doc.add_heading("Summary of Extracted Text", level=1)
        for para in summary.split("\n\n"):
            p=doc.add_paragraph(para)
            p.alignment=WD_PARAGRAPH_ALIGNMENT.LEFT
        doc.save(docx_path)
        print(f"\n✅ DOCX updated with summary: {docx_path}")

    if save_choice in ['pdf','both']:
        pdf_summary_path=os.path.join(output_folder,f"summary_{output_number}.pdf")
        temp_doc_path=os.path.join(output_folder,f"temp_summary_{output_number}.docx")
        temp_doc=Document()
        temp_doc.add_heading("Summary of Extracted Text",level=1)
        for para in summary.split("\n\n"):
            p=temp_doc.add_paragraph(para)
            p.alignment=WD_PARAGRAPH_ALIGNMENT.LEFT
        temp_doc.save(temp_doc_path)
        convert(temp_doc_path,pdf_summary_path)
        os.remove(temp_doc_path)
        print(f"✅ PDF summary saved: {pdf_summary_path}")

else:
    print("\nNo text extracted to summarize.")
