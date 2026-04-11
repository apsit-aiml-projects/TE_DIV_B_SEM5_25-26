import re
import string
from collections import Counter, defaultdict
import math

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