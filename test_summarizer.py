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
        
        # Hardcoded sentence starters that indicate new important points
        self.sentence_starters = {
            'the study', 'research shows', 'evidence suggests', 'according to',
            'therefore', 'as a result', 'consequently', 'furthermore', 'moreover',
            'however', 'on the other hand', 'in conclusion', 'ultimately',
            'finally', 'notably', 'importantly', 'significantly', 'recently',
            'has been', 'was', 'is', 'are', 'have', 'scientists', 'researchers'
        }

    def clean_text(self, text):
        """Clean and normalize text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\'\"]', '', text)
        return text

    def tokenize_sentences(self, text):
        """Split text into sentences"""
        # Handle various sentence endings
        text = re.sub(r'(?<=[.!?])\s+(?=[A-Z])', '|||', text)
        sentences = text.split('|||')
        sentences = [s.strip() for s in sentences if s.strip()]
        return sentences

    def tokenize_words(self, text):
        """Convert text to words"""
        # Convert to lowercase
        text = text.lower()
        # Remove punctuation
        text = re.sub(r'[^\w\s]', ' ', text)
        # Split into words
        words = text.split()
        return words

    def calculate_word_frequencies(self, sentences):
        """Calculate frequency of each word (excluding stop words)"""
        word_freq = Counter()
        total_words = 0
        
        for sentence in sentences:
            words = self.tokenize_words(sentence)
            for word in words:
                if word not in self.stop_words and len(word) > 2:
                    word_freq[word] += 1
                    total_words += 1
        
        # Normalize frequencies
        if total_words > 0:
            for word in word_freq:
                word_freq[word] = word_freq[word] / total_words
        
        return word_freq

    def calculate_sentence_scores(self, sentences, word_freq):
        """Score each sentence based on word frequencies and other factors"""
        sentence_scores = {}
        
        for idx, sentence in enumerate(sentences):
            words = self.tokenize_words(sentence)
            
            # Score 1: Word frequency score
            word_freq_score = 0
            for word in words:
                if word in word_freq:
                    word_freq_score += word_freq[word]
            
            # Normalize by sentence length to avoid bias towards longer sentences
            if len(words) > 0:
                word_freq_score = word_freq_score / len(words)
            
            # Score 2: Sentence position (earlier sentences are often more important)
            position_score = 1 / (idx + 1) * 0.1
            
            # Score 3: Sentence length score (not too short, not too long)
            length_score = min(len(words), 30) / 30
            
            # Score 4: Importance keywords
            importance_score = 0
            sentence_lower = sentence.lower()
            for keyword in self.importance_keywords:
                if keyword in sentence_lower:
                    importance_score += 0.5
            
            # Score 5: Sentence starter score
            starter_score = 0
            for starter in self.sentence_starters:
                if sentence_lower.startswith(starter.lower()):
                    starter_score = 0.3
                    break
            
            # Combine all scores with weights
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
        """Calculate similarity between sentences using word overlap"""
        similarity_matrix = defaultdict(lambda: defaultdict(float))
        
        for i in range(len(sentences)):
            for j in range(len(sentences)):
                if i != j:
                    words_i = set(self.tokenize_words(sentences[i]))
                    words_j = set(self.tokenize_words(sentences[j]))
                    
                    # Remove stop words
                    words_i = {w for w in words_i if w not in self.stop_words}
                    words_j = {w for w in words_j if w not in self.stop_words}
                    
                    # Jaccard similarity
                    if len(words_i | words_j) > 0:
                        similarity = len(words_i & words_j) / len(words_i | words_j)
                        similarity_matrix[i][j] = similarity
        
        return similarity_matrix

    def apply_redundancy_filtering(self, sentence_scores, similarity_matrix, redundancy_threshold=0.5):
        """Reduce redundancy by penalizing sentences similar to higher-scoring ones"""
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
        """Generate extractive summary from text"""
        # Clean the text
        text = self.clean_text(text)
        
        # Check if text is valid
        if not text or len(text.strip()) < 50:
            return "Text too short to summarize."
        
        # Tokenize into sentences
        sentences = self.tokenize_sentences(text)
        
        if len(sentences) < 2:
            return text
        
        # Calculate word frequencies
        word_freq = self.calculate_word_frequencies(sentences)
        
        # Score each sentence
        sentence_scores = self.calculate_sentence_scores(sentences, word_freq)
        
        # Calculate sentence similarity
        similarity_matrix = self.calculate_sentence_similarity(sentences)
        
        # Apply redundancy filtering
        selected_indices = self.apply_redundancy_filtering(
            sentence_scores, 
            similarity_matrix,
            redundancy_threshold
        )
        
        # Determine number of sentences to include
        num_sentences = max(1, int(len(sentences) * summary_ratio))
        
        # Select top scoring non-redundant sentences
        if len(selected_indices) > num_sentences:
            top_indices = sorted(
                selected_indices,
                key=lambda x: sentence_scores[x],
                reverse=True
            )[:num_sentences]
        else:
            top_indices = selected_indices
        
        # Sort by original order to maintain coherence
        summary_indices = sorted(top_indices)
        
        # Build summary
        summary_sentences = [sentences[i] for i in summary_indices]
        summary = ' '.join(summary_sentences)
        
        return summary

    def get_key_statistics(self, text):
        """Get statistics about the text"""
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
        """Extract top keywords from text"""
        sentences = self.tokenize_sentences(self.clean_text(text))
        word_freq = self.calculate_word_frequencies(sentences)
        
        top_keywords = word_freq.most_common(num_keywords)
        return [(word, round(freq * 100, 2)) for word, freq in top_keywords]


# Example usage and testing
if __name__ == "__main__":
    summarizer = CustomSummarizer()
    
    # Test text 1: Technology article
    test_text_1 = """
    Artificial intelligence has revolutionized many industries in recent years. Machine learning algorithms 
    now power recommendation systems, autonomous vehicles, and medical diagnostic tools. The impact of AI 
    has been particularly significant in healthcare, where researchers have developed models that can detect 
    diseases earlier than human specialists. However, there remain important concerns about privacy and 
    data security. Companies must invest heavily in protecting user information while deploying these 
    powerful technologies. The future of AI depends on balancing innovation with ethical considerations. 
    Scientists continue to work on creating more transparent and interpretable models. Furthermore, 
    governments are establishing new regulations to ensure responsible AI development. Education programs 
    are also emerging to prepare the workforce for an AI-driven economy.
    """
    
    # Test text 2: Business news
    test_text_2 = """
    The global technology sector experienced significant growth this quarter. Major tech companies reported 
    record revenues and expanded their market share. Cloud computing services showed the most notable increases, 
    driven by increased adoption among enterprises. Data centers became increasingly important as businesses 
    shifted to remote work models. Cybersecurity emerged as a critical concern for organizations worldwide. 
    Investment in security infrastructure has therefore increased substantially. Startups focusing on AI and 
    machine learning attracted billions in venture capital funding. The competitive landscape intensified as 
    new players entered the market. Meanwhile, regulatory challenges posed obstacles for some companies. 
    Overall, the technology sector demonstrated remarkable resilience and continued innovation.
    """
    
    print("=" * 80)
    print("CUSTOM TEXT SUMMARIZER - NO PRE-TRAINED MODELS")
    print("=" * 80)
    
    # Test 1
    print("\n[TEST 1: Technology Article]\n")
    print("Original Text:")
    print(test_text_1.strip())
    
    stats = summarizer.get_key_statistics(test_text_1)
    print(f"\nStatistics: {stats['total_sentences']} sentences, {stats['total_words']} words")
    
    summary = summarizer.generate_summary(test_text_1, summary_ratio=0.4)
    print(f"\nGenerated Summary (40% compression):")
    print(summary)
    
    keywords = summarizer.get_top_keywords(test_text_1, num_keywords=8)
    print(f"\nTop Keywords:")
    for word, freq in keywords:
        print(f"  - {word}: {freq}%")
    
    # Test 2
    print("\n" + "=" * 80)
    print("\n[TEST 2: Business News]\n")
    print("Original Text:")
    print(test_text_2.strip())
    
    stats = summarizer.get_key_statistics(test_text_2)
    print(f"\nStatistics: {stats['total_sentences']} sentences, {stats['total_words']} words")
    
    summary = summarizer.generate_summary(test_text_2, summary_ratio=0.35)
    print(f"\nGenerated Summary (35% compression):")
    print(summary)
    
    keywords = summarizer.get_top_keywords(test_text_2, num_keywords=8)
    print(f"\nTop Keywords:")
    for word, freq in keywords:
        print(f"  - {word}: {freq}%")
    
    # Interactive mode
    print("\n" + "=" * 80)
    print("\n[INTERACTIVE MODE - CLIMATE CHANGE EXAMPLE]\n")
    
    user_text = """
    Climate change has become one of the most pressing global challenges. Scientists have documented significant 
    increases in average global temperatures over the past century. Rising temperatures cause melting ice caps and 
    increasing sea levels. These changes threaten coastal communities and ecosystems worldwide. Governments have 
    therefore committed to reducing carbon emissions. Renewable energy sources like solar and wind power are becoming 
    increasingly important. Companies are investing in sustainable practices to minimize their environmental impact. 
    International agreements aim to coordinate global climate action. Education about climate science is crucial for 
    public awareness. Young people increasingly demand climate action from world leaders.
    """
    
    print("Input Text:")
    print(user_text.strip())
    
    summary = summarizer.generate_summary(user_text, summary_ratio=0.35)
    print(f"\nSummary (35% of original):")
    print(summary)
    
    keywords = summarizer.get_top_keywords(user_text, num_keywords=10)
    print(f"\nExtracted Keywords:")
    for word, freq in keywords:
        print(f"  - {word}: {freq}%")
    
    # User input mode
    print("\n" + "=" * 80)
    print("\n[USER INPUT MODE - PASTE YOUR OWN TEXT]\n")
    
    user_choice = input("Do you want to enter your own text for summarization? (yes/no): ").strip().lower()
    
    if user_choice in ['yes', 'y']:
        print("\nEnter your text (type 'END' on a new line when finished):")
        lines = []
        while True:
            line = input()
            if line.strip().upper() == 'END':
                break
            lines.append(line)
        
        custom_text = '\n'.join(lines)
        
        if custom_text.strip():
            print("\n" + "-" * 80)
            print("Analyzing your text...\n")
            
            stats = summarizer.get_key_statistics(custom_text)
            print(f"Text Statistics:")
            print(f"  - Total Sentences: {stats['total_sentences']}")
            print(f"  - Total Words: {stats['total_words']}")
            print(f"  - Unique Words: {stats['unique_words']}")
            print(f"  - Average Words/Sentence: {stats['avg_words_per_sentence']:.2f}")
            print(f"  - Shortest Sentence: {stats['shortest_sentence']} words")
            print(f"  - Longest Sentence: {stats['longest_sentence']} words")
            
            ratio_input = input("\nEnter summary ratio (0.2-0.5, default 0.3): ").strip()
            try:
                summary_ratio = float(ratio_input) if ratio_input else 0.3
                summary_ratio = max(0.2, min(0.5, summary_ratio))
            except ValueError:
                summary_ratio = 0.3
            
            print(f"\nGenerating summary ({int(summary_ratio * 100)}% compression)...\n")
            custom_summary = summarizer.generate_summary(custom_text, summary_ratio=summary_ratio)
            
            print("Generated Summary:")
            print(custom_summary)
            
            keywords = summarizer.get_top_keywords(custom_text, num_keywords=12)
            print(f"\nTop Keywords from Your Text:")
            for i, (word, freq) in enumerate(keywords, 1):
                print(f"  {i}. {word}: {freq}%")
            
            print("\n" + "-" * 80)
            print(f"\nCompression Rate: {len(custom_summary.split())} words → {len(custom_text.split())} words")
            print(f"Reduction: {100 - (len(custom_summary.split()) / len(custom_text.split()) * 100):.1f}%")
        else:
            print("\nNo text entered. Skipping custom summarization.")
    else:
        print("\nDemo completed. Thank you for using Custom Summarizer!")
    
    print("\n" + "=" * 80)
    print("SUMMARIZATION COMPLETE")
    print("=" * 80)