from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import base64
import os
import io
import re
import string
from collections import Counter, defaultdict
import requests
from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# ============================================
# Text Summarizer Class (from your code)
# ============================================
class CustomSummarizer:
    def __init__(self):
        self.stop_words = {
            'a', 'about', 'above', 'after', 'again', 'against', 'all', 'am', 'an',
            'and', 'any', 'are', 'as', 'at', 'be', 'because', 'been', 'before',
            'being', 'below', 'between', 'both', 'but', 'by', 'can', 'could', 'did',
            'do', 'does', 'doing', 'down', 'during', 'each', 'few', 'for', 'from',
            'further', 'had', 'has', 'have', 'having', 'he', 'her', 'here', 'hers',
            'herself', 'him', 'himself', 'his', 'how', 'i', 'if', 'in', 'into',
            'is', 'it', 'its', 'itself', 'just', 'me', 'might', 'more', 'most',
            'must', 'my', 'myself', 'no', 'nor', 'not', 'of', 'off', 'on', 'once',
            'only', 'or', 'other', 'our', 'ours', 'ourselves', 'out', 'over',
            'own', 'same', 'should', 'so', 'some', 'such', 'than', 'that', 'the',
            'their', 'theirs', 'them', 'themselves', 'then', 'there', 'these',
            'they', 'this', 'those', 'through', 'to', 'too', 'under', 'until',
            'up', 'very', 'was', 'we', 'were', 'what', 'when', 'where', 'which',
            'while', 'who', 'whom', 'why', 'with', 'you', 'your', 'yours',
            'yourself', 'yourselves', 'would', 'also', 'however', 'therefore',
            'thus', 'hence', 'moreover', 'furthermore', 'besides', 'instead',
            'rather', 'quite', 'still', 'already', 'yet', 'else', 'even'
        }
        
        self.importance_keywords = {
            'important', 'significant', 'critical', 'essential', 'crucial',
            'major', 'primary', 'key', 'main', 'principal', 'prominent',
            'notable', 'remarkable', 'outstanding', 'exceptional', 'unique',
            'novel', 'breakthrough', 'discovery', 'innovation', 'revolution',
            'success', 'achievement', 'victory', 'triumph', 'solution',
            'problem', 'challenge', 'issue', 'concern', 'matter', 'topic'
        }
        
        self.sentence_starters = {
            'the study', 'research shows', 'evidence suggests', 'according to',
            'therefore', 'as a result', 'consequently', 'furthermore', 'moreover',
            'however', 'on the other hand', 'in conclusion', 'ultimately',
            'finally', 'notably', 'importantly', 'significantly', 'recently',
            'has been', 'was', 'is', 'are', 'have', 'scientists', 'researchers'
        }

    def clean_text(self, text):
        text = re.sub(r'\s+', ' ', text).strip()
        text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\'\"]', '', text)
        return text

    def tokenize_sentences(self, text):
        text = re.sub(r'(?<=[.!?])\s+(?=[A-Z])', '|||', text)
        sentences = text.split('|||')
        sentences = [s.strip() for s in sentences if s.strip()]
        return sentences

    def tokenize_words(self, text):
        text = text.lower()
        text = re.sub(r'[^\w\s]', ' ', text)
        words = text.split()
        return words

    def calculate_word_frequencies(self, sentences):
        word_freq = Counter()
        total_words = 0
        
        for sentence in sentences:
            words = self.tokenize_words(sentence)
            for word in words:
                if word not in self.stop_words and len(word) > 2:
                    word_freq[word] += 1
                    total_words += 1
        
        if total_words > 0:
            for word in word_freq:
                word_freq[word] = word_freq[word] / total_words
        
        return word_freq

    def calculate_sentence_scores(self, sentences, word_freq):
        sentence_scores = {}
        
        for idx, sentence in enumerate(sentences):
            words = self.tokenize_words(sentence)
            
            word_freq_score = 0
            for word in words:
                if word in word_freq:
                    word_freq_score += word_freq[word]
            
            if len(words) > 0:
                word_freq_score = word_freq_score / len(words)
            
            position_score = 1 / (idx + 1) * 0.1
            length_score = min(len(words), 30) / 30
            
            importance_score = 0
            sentence_lower = sentence.lower()
            for keyword in self.importance_keywords:
                if keyword in sentence_lower:
                    importance_score += 0.5
            
            starter_score = 0
            for starter in self.sentence_starters:
                if sentence_lower.startswith(starter.lower()):
                    starter_score = 0.3
                    break
            
            total_score = (
                word_freq_score * 0.4 +
                position_score * 0.2 +
                length_score * 0.15 +
                importance_score * 0.15 +
                starter_score * 0.1
            )
            
            sentence_scores[idx] = total_score
        
        return sentence_scores

    def calculate_sentence_similarity(self, sentences):
        similarity_matrix = defaultdict(lambda: defaultdict(float))
        
        for i in range(len(sentences)):
            for j in range(len(sentences)):
                if i != j:
                    words_i = set(self.tokenize_words(sentences[i]))
                    words_j = set(self.tokenize_words(sentences[j]))
                    
                    words_i = {w for w in words_i if w not in self.stop_words}
                    words_j = {w for w in words_j if w not in self.stop_words}
                    
                    if len(words_i | words_j) > 0:
                        similarity = len(words_i & words_j) / len(words_i | words_j)
                        similarity_matrix[i][j] = similarity
        
        return similarity_matrix

    def apply_redundancy_filtering(self, sentence_scores, similarity_matrix, redundancy_threshold=0.5):
        sorted_sentences = sorted(sentence_scores.items(), key=lambda x: x[1], reverse=True)
        
        selected_indices = set()
        for idx, score in sorted_sentences:
            is_redundant = False
            
            for selected_idx in selected_indices:
                similarity = similarity_matrix[idx][selected_idx]
                if similarity > redundancy_threshold:
                    is_redundant = True
                    break
            
            if not is_redundant:
                selected_indices.add(idx)
        
        return selected_indices

    def generate_summary(self, text, summary_ratio=0.3, redundancy_threshold=0.5):
        text = self.clean_text(text)
        
        if not text or len(text.strip()) < 50:
            return "Text too short to summarize."
        
        sentences = self.tokenize_sentences(text)
        
        if len(sentences) < 2:
            return text
        
        word_freq = self.calculate_word_frequencies(sentences)
        sentence_scores = self.calculate_sentence_scores(sentences, word_freq)
        similarity_matrix = self.calculate_sentence_similarity(sentences)
        
        selected_indices = self.apply_redundancy_filtering(
            sentence_scores, 
            similarity_matrix,
            redundancy_threshold
        )
        
        num_sentences = max(1, int(len(sentences) * summary_ratio))
        
        if len(selected_indices) > num_sentences:
            top_indices = sorted(
                selected_indices,
                key=lambda x: sentence_scores[x],
                reverse=True
            )[:num_sentences]
        else:
            top_indices = selected_indices
        
        summary_indices = sorted(top_indices)
        summary_sentences = [sentences[i] for i in summary_indices]
        summary = ' '.join(summary_sentences)
        
        return summary

    def get_key_statistics(self, text):
        sentences = self.tokenize_sentences(self.clean_text(text))
        words = self.tokenize_words(text)
        words_no_stop = [w for w in words if w not in self.stop_words]
        
        stats = {
            'total_sentences': len(sentences),
            'total_words': len(words),
            'unique_words': len(set(words_no_stop)),
            'avg_words_per_sentence': len(words) / len(sentences) if sentences else 0,
            'shortest_sentence': min(len(s.split()) for s in sentences) if sentences else 0,
            'longest_sentence': max(len(s.split()) for s in sentences) if sentences else 0
        }
        return stats

    def get_top_keywords(self, text, num_keywords=10):
        sentences = self.tokenize_sentences(self.clean_text(text))
        word_freq = self.calculate_word_frequencies(sentences)
        
        top_keywords = word_freq.most_common(num_keywords)
        return [(word, round(freq * 100, 2)) for word, freq in top_keywords]


# Initialize summarizer
summarizer = CustomSummarizer()

# ============================================
# API Routes
# ============================================

@app.route('/summarize', methods=['POST'])
def summarize():
    try:
        data = request.json
        text = data.get('text', '')
        summary_ratio = data.get('summary_ratio', 0.3)
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        summary = summarizer.generate_summary(text, summary_ratio=summary_ratio)
        keywords = summarizer.get_top_keywords(text, num_keywords=10)
        stats = summarizer.get_key_statistics(text)
        
        return jsonify({
            'summary': summary,
            'keywords': keywords,
            'statistics': stats
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/ocr', methods=['POST'])
def ocr():
    try:
        # Get the uploaded image
        if 'image' not in request.files:
            return jsonify({'error': 'No image uploaded'}), 400
        
        image = request.files['image']
        
        # Read and encode the image
        img_data = base64.b64encode(image.read()).decode()
        
        # Google Vision API key (REPLACE WITH YOUR OWN KEY!)
        API_KEY = ""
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
        
        # Extract text from response
        extracted_text = ""
        if "responses" in result and len(result["responses"]) > 0:
            full_text = result["responses"][0].get("fullTextAnnotation", {})
            extracted_text = full_text.get("text", "No text detected")
        else:
            extracted_text = "Error processing image"
        
        return jsonify({'text': extracted_text})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/download-docx', methods=['POST'])
def download_docx():
    try:
        data = request.json
        text = data.get('text', '')
        image_data = data.get('image_data', '')
        
        # Create DOCX document
        doc = Document()
        doc.add_heading('OCR Extracted Text', 0)
        
        # Add image if provided
        if image_data and image_data.startswith('data:image'):
            # Extract base64 data
            image_base64 = image_data.split(',')[1]
            image_bytes = base64.b64decode(image_base64)
            
            # Save temporary image
            temp_image_path = 'temp_image.png'
            with open(temp_image_path, 'wb') as f:
                f.write(image_bytes)
            
            # Add to document
            doc.add_picture(temp_image_path, width=Inches(5))
            
            # Clean up
            os.remove(temp_image_path)
        
        doc.add_paragraph('\nExtracted Text:\n')
        doc.add_paragraph(text)
        
        # Save to BytesIO
        docx_io = io.BytesIO()
        doc.save(docx_io)
        docx_io.seek(0)
        
        return send_file(
            docx_io,
            mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            as_attachment=True,
            download_name='ocr_output.docx'
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'message': 'Backend is running'})


if __name__ == '__main__':
    print("=" * 60)
    print("🚀 Flask Backend Server Starting...")
    print("=" * 60)
    print("📍 Server running at: http://localhost:5000")
    print("🔗 Make sure your React app connects to this URL")
    print("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=5000)