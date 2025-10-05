"""
PDF Summarizer Module
Handles PDF text extraction and summarization using various techniques.
"""

import PyPDF2
import re
from typing import Optional, List, Dict
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.stem import PorterStemmer
from collections import Counter
import heapq
import warnings

# Suppress warnings
warnings.filterwarnings('ignore')

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')


class PDFSummarizer:
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        self.stemmer = PorterStemmer()
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """
        Extract text from PDF file.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Extracted text as string
        """
        text = ""
        
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page_num, page in enumerate(pdf_reader.pages):
                    try:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
                    except Exception as e:
                        print(f"Warning: Could not extract text from page {page_num + 1}: {e}")
                        continue
                        
        except Exception as e:
            raise Exception(f"Failed to read PDF file: {str(e)}")
        
        if not text.strip():
            raise Exception("No text could be extracted from the PDF. The file might be image-based or corrupted.")
        
        return text
    
    def clean_text(self, text: str) -> str:
        """
        Clean and preprocess the extracted text.
        
        Args:
            text: Raw text to clean
            
        Returns:
            Cleaned text
        """
        # Remove extra whitespace and normalize
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'\n+', '\n', text)
        
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s\.\!\?\;\:\,\-\(\)]', '', text)
        
        # Remove page numbers and headers/footers (common patterns)
        text = re.sub(r'^\d+\s*$', '', text, flags=re.MULTILINE)
        text = re.sub(r'Page \d+', '', text, flags=re.IGNORECASE)
        
        return text.strip()
    
    def preprocess_text(self, text: str) -> List[str]:
        """
        Preprocess text for summarization.
        
        Args:
            text: Cleaned text
            
        Returns:
            List of processed sentences
        """
        # Tokenize into sentences
        sentences = sent_tokenize(text)
        
        # Filter out very short sentences
        sentences = [s for s in sentences if len(s.split()) >= 5]
        
        return sentences
    
    def calculate_sentence_scores(self, sentences: List[str]) -> Dict[int, float]:
        """
        Calculate importance scores for each sentence using TF-IDF approach.
        
        Args:
            sentences: List of sentences to score
            
        Returns:
            Dictionary mapping sentence index to score
        """
        # Tokenize and process all sentences
        processed_sentences = []
        for sentence in sentences:
            words = word_tokenize(sentence.lower())
            words = [self.stemmer.stem(word) for word in words 
                    if word.isalnum() and word not in self.stop_words]
            processed_sentences.append(words)
        
        # Calculate word frequencies
        word_freq = Counter()
        for sentence_words in processed_sentences:
            word_freq.update(sentence_words)
        
        # Calculate sentence scores
        sentence_scores = {}
        for i, sentence_words in enumerate(processed_sentences):
            if not sentence_words:
                sentence_scores[i] = 0
                continue
            
            # Calculate score based on word frequencies
            score = sum(word_freq[word] for word in sentence_words)
            # Normalize by sentence length
            sentence_scores[i] = score / len(sentence_words)
        
        return sentence_scores
    
    def extract_keywords(self, text: str, num_keywords: int = 10) -> List[str]:
        """
        Extract key terms from the text.
        
        Args:
            text: Input text
            num_keywords: Number of keywords to extract
            
        Returns:
            List of keywords
        """
        # Tokenize and process words
        words = word_tokenize(text.lower())
        words = [self.stemmer.stem(word) for word in words 
                if word.isalnum() and word not in self.stop_words and len(word) > 2]
        
        # Calculate word frequencies
        word_freq = Counter(words)
        
        # Get most common words
        keywords = [word for word, _ in word_freq.most_common(num_keywords)]
        
        return keywords
    
    def generate_bullet_summary(self, sentences: List[str], sentence_scores: Dict[int, float], 
                               num_sentences: int) -> str:
        """Generate bullet-point style summary."""
        # Get top sentences
        top_sentences = heapq.nlargest(num_sentences, sentence_scores.items(), key=lambda x: x[1])
        
        summary_lines = []
        for i, (sent_idx, score) in enumerate(top_sentences, 1):
            sentence = sentences[sent_idx].strip()
            # Clean up the sentence
            sentence = re.sub(r'^[•\-\*]\s*', '', sentence)
            summary_lines.append(f"• {sentence}")
        
        return "\n".join(summary_lines)
    
    def generate_paragraph_summary(self, sentences: List[str], sentence_scores: Dict[int, float], 
                                  num_sentences: int) -> str:
        """Generate paragraph-style summary."""
        # Get top sentences and sort by original order
        top_sentences = heapq.nlargest(num_sentences, sentence_scores.items(), key=lambda x: x[1])
        top_sentences.sort(key=lambda x: x[0])  # Sort by original position
        
        summary_sentences = []
        for sent_idx, _ in top_sentences:
            sentence = sentences[sent_idx].strip()
            summary_sentences.append(sentence)
        
        return " ".join(summary_sentences)
    
    def generate_key_points_summary(self, text: str, keywords: List[str], 
                                   num_sentences: int) -> str:
        """Generate key points summary focusing on important terms."""
        sentences = sent_tokenize(text)
        
        # Score sentences based on keyword presence
        keyword_scores = {}
        for i, sentence in enumerate(sentences):
            sentence_lower = sentence.lower()
            score = sum(1 for keyword in keywords if keyword in sentence_lower)
            if score > 0:
                keyword_scores[i] = score
        
        # Get top sentences
        top_sentences = heapq.nlargest(num_sentences, keyword_scores.items(), key=lambda x: x[1])
        top_sentences.sort(key=lambda x: x[0])  # Sort by original position
        
        summary_lines = []
        for i, (sent_idx, score) in enumerate(top_sentences, 1):
            sentence = sentences[sent_idx].strip()
            summary_lines.append(f"{i}. {sentence}")
        
        return "\n".join(summary_lines)
    
    def summarize_pdf(self, pdf_path: str, length_ratio: float = 0.5, 
                     style: str = "bullet") -> str:
        """
        Main method to summarize a PDF file.
        
        Args:
            pdf_path: Path to the PDF file
            length_ratio: Ratio of original length for summary (0.1 to 0.9)
            style: Summary style ("bullet", "paragraph", "key_points")
            
        Returns:
            Generated summary
        """
        try:
            # Extract text from PDF
            raw_text = self.extract_text_from_pdf(pdf_path)
            
            # Clean the text
            cleaned_text = self.clean_text(raw_text)
            
            # Preprocess text
            sentences = self.preprocess_text(cleaned_text)
            
            if len(sentences) < 3:
                raise Exception("PDF contains too few sentences to generate a meaningful summary.")
            
            # Calculate number of sentences for summary
            num_sentences = max(1, int(len(sentences) * length_ratio))
            
            # Generate summary based on style
            if style == "bullet":
                sentence_scores = self.calculate_sentence_scores(sentences)
                summary = self.generate_bullet_summary(sentences, sentence_scores, num_sentences)
            elif style == "paragraph":
                sentence_scores = self.calculate_sentence_scores(sentences)
                summary = self.generate_paragraph_summary(sentences, sentence_scores, num_sentences)
            elif style == "key_points":
                keywords = self.extract_keywords(cleaned_text)
                summary = self.generate_key_points_summary(cleaned_text, keywords, num_sentences)
            else:
                raise ValueError(f"Unknown summary style: {style}")
            
            # Add header with metadata
            file_name = pdf_path.split('/')[-1].split('\\')[-1]
            header = f"SUMMARY OF: {file_name}\n"
            header += f"Original Length: {len(sentences)} sentences\n"
            header += f"Summary Length: {num_sentences} sentences ({length_ratio*100:.0f}% of original)\n"
            header += f"Style: {style.replace('_', ' ').title()}\n"
            header += "="*50 + "\n\n"
            
            return header + summary
            
        except Exception as e:
            raise Exception(f"Failed to summarize PDF: {str(e)}")
    
    def get_document_info(self, pdf_path: str) -> Dict[str, any]:
        """
        Get basic information about the PDF document.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary with document information
        """
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                info = {
                    'num_pages': len(pdf_reader.pages),
                    'title': pdf_reader.metadata.get('/Title', 'Unknown') if pdf_reader.metadata else 'Unknown',
                    'author': pdf_reader.metadata.get('/Author', 'Unknown') if pdf_reader.metadata else 'Unknown',
                    'subject': pdf_reader.metadata.get('/Subject', 'Unknown') if pdf_reader.metadata else 'Unknown',
                    'creator': pdf_reader.metadata.get('/Creator', 'Unknown') if pdf_reader.metadata else 'Unknown'
                }
                
                return info
                
        except Exception as e:
            raise Exception(f"Failed to get document info: {str(e)}")
