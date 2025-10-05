import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import PyPDF2
import pdfplumber
import os
import threading
from collections import Counter
import re

class SimplePDFSummarizer:
    def __init__(self, root):
        self.root = root
        self.root.title("Simple PDF Summarizer")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')
        
        self.setup_ui()
    
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # File selection section
        file_frame = ttk.LabelFrame(main_frame, text="PDF File Selection", padding="5")
        file_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        file_frame.columnconfigure(1, weight=1)
        
        ttk.Label(file_frame, text="PDF File:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.file_path_var = tk.StringVar()
        file_entry = ttk.Entry(file_frame, textvariable=self.file_path_var, state="readonly")
        file_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(file_frame, text="Browse", command=self.browse_file).grid(row=0, column=2)
        
        # Summary options
        options_frame = ttk.LabelFrame(main_frame, text="Summary Options", padding="5")
        options_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(options_frame, text="Summary Type:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.summary_type_var = tk.StringVar(value="key_sentences")
        type_combo = ttk.Combobox(options_frame, textvariable=self.summary_type_var, 
                                values=["key_sentences", "word_frequency", "section_headings"], 
                                state="readonly", width=20)
        type_combo.grid(row=0, column=1, sticky=tk.W, padx=(0, 20))
        
        ttk.Label(options_frame, text="Max Sentences:").grid(row=0, column=2, sticky=tk.W, padx=(0, 5))
        self.max_sentences_var = tk.StringVar(value="5")
        sentences_spin = ttk.Spinbox(options_frame, from_=3, to=20, textvariable=self.max_sentences_var, width=10)
        sentences_spin.grid(row=0, column=3, sticky=tk.W)
        
        # Process button
        self.process_btn = ttk.Button(main_frame, text="Generate Summary", 
                                    command=self.process_pdf, state="disabled")
        self.process_btn.grid(row=2, column=0, columnspan=2, pady=(0, 10))
        
        # Progress bar
        self.progress_var = tk.StringVar(value="Ready")
        ttk.Label(main_frame, textvariable=self.progress_var).grid(row=3, column=0, columnspan=2, pady=(0, 5))
        
        self.progress_bar = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress_bar.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Results section
        results_frame = ttk.LabelFrame(main_frame, text="Summary Results", padding="5")
        results_frame.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)
        
        self.results_text = scrolledtext.ScrolledText(results_frame, height=15, wrap=tk.WORD)
        self.results_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Copy button
        ttk.Button(results_frame, text="Copy Summary", command=self.copy_summary).grid(row=1, column=0, pady=(5, 0))
    
    def browse_file(self):
        """Browse for PDF file"""
        file_path = filedialog.askopenfilename(
            title="Select PDF File",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if file_path:
            self.file_path_var.set(file_path)
            self.process_btn.config(state="normal")
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF using multiple methods"""
        text = ""
        
        # Try pdfplumber first (better for complex layouts)
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            print(f"pdfplumber failed: {e}")
        
        # Fallback to PyPDF2 if pdfplumber fails or returns empty text
        if not text.strip():
            try:
                with open(pdf_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
            except Exception as e:
                print(f"PyPDF2 failed: {e}")
        
        return text.strip()
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Remove extra whitespace and normalize
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)]', '', text)
        return text.strip()
    
    def extract_key_sentences(self, text: str, max_sentences: int = 5) -> str:
        """Extract key sentences based on word frequency and position"""
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
        
        if not sentences:
            return "No meaningful sentences found in the document."
        
        # Calculate word frequencies
        words = re.findall(r'\b\w+\b', text.lower())
        word_freq = Counter(words)
        
        # Remove common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them'}
        
        # Score sentences based on word frequency and position
        sentence_scores = []
        for i, sentence in enumerate(sentences):
            sentence_words = re.findall(r'\b\w+\b', sentence.lower())
            score = sum(word_freq[word] for word in sentence_words if word not in stop_words)
            
            # Boost score for sentences at the beginning (often contain main topics)
            if i < len(sentences) * 0.3:
                score *= 1.2
            
            # Boost score for longer sentences (often more informative)
            if len(sentence) > 100:
                score *= 1.1
            
            sentence_scores.append((score, sentence))
        
        # Sort by score and take top sentences
        sentence_scores.sort(key=lambda x: x[0], reverse=True)
        top_sentences = [sent for score, sent in sentence_scores[:max_sentences]]
        
        return "Key sentences from the document:\n\n" + "\n".join(f"• {sent}" for sent in top_sentences)
    
    def extract_word_frequency(self, text: str) -> str:
        """Extract most frequent words and phrases"""
        words = re.findall(r'\b\w+\b', text.lower())
        
        # Remove stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them', 'one', 'two', 'three', 'first', 'second', 'third', 'new', 'old', 'good', 'bad', 'great', 'small', 'large', 'big', 'little', 'much', 'many', 'some', 'all', 'no', 'not', 'only', 'also', 'very', 'more', 'most', 'other', 'another', 'such', 'each', 'every', 'any', 'same', 'different', 'last', 'next', 'few', 'several', 'own', 'same', 'here', 'there', 'where', 'when', 'why', 'how', 'what', 'who', 'which', 'whose', 'whom'}
        
        filtered_words = [word for word in words if word not in stop_words and len(word) > 3]
        word_freq = Counter(filtered_words)
        
        # Get top words
        top_words = word_freq.most_common(20)
        
        result = "Most frequent important words in the document:\n\n"
        for word, count in top_words:
            result += f"• {word}: {count} occurrences\n"
        
        return result
    
    def extract_section_headings(self, text: str) -> str:
        """Extract potential section headings and structure"""
        lines = text.split('\n')
        headings = []
        
        for line in lines:
            line = line.strip()
            # Look for lines that might be headings (short, capitalized, etc.)
            if (len(line) < 100 and 
                len(line) > 5 and 
                (line.isupper() or 
                 line.istitle() or 
                 line.startswith(('Chapter', 'Section', 'Part', 'Introduction', 'Conclusion', 'Summary')))):
                headings.append(line)
        
        if headings:
            return "Document structure and headings:\n\n" + "\n".join(f"• {heading}" for heading in headings[:15])
        else:
            return "No clear section headings found in the document."
    
    def generate_summary(self, text: str) -> str:
        """Generate summary based on selected type"""
        summary_type = self.summary_type_var.get()
        max_sentences = int(self.max_sentences_var.get())
        
        if summary_type == "key_sentences":
            return self.extract_key_sentences(text, max_sentences)
        elif summary_type == "word_frequency":
            return self.extract_word_frequency(text)
        elif summary_type == "section_headings":
            return self.extract_section_headings(text)
        else:
            return "Unknown summary type selected."
    
    def process_pdf(self):
        """Process PDF file and generate summary"""
        def process_thread():
            try:
                self.progress_var.set("Extracting text from PDF...")
                self.progress_bar.start()
                
                pdf_path = self.file_path_var.get()
                text = self.extract_text_from_pdf(pdf_path)
                
                if not text:
                    raise Exception("No text could be extracted from the PDF")
                
                self.progress_var.set("Generating summary...")
                cleaned_text = self.clean_text(text)
                summary = self.generate_summary(cleaned_text)
                
                # Update UI in main thread
                self.root.after(0, lambda: self.display_summary(summary))
                
            except Exception as e:
                self.root.after(0, lambda: self.show_error(str(e)))
            finally:
                self.root.after(0, lambda: self.progress_bar.stop())
                self.root.after(0, lambda: self.progress_var.set("Ready"))
        
        # Start processing in background thread
        thread = threading.Thread(target=process_thread)
        thread.daemon = True
        thread.start()
    
    def display_summary(self, summary: str):
        """Display the generated summary"""
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(1.0, summary)
        self.progress_var.set("Summary generated successfully!")
    
    def show_error(self, error_message: str):
        """Show error message"""
        messagebox.showerror("Error", error_message)
        self.progress_var.set("Error occurred")
    
    def copy_summary(self):
        """Copy summary to clipboard"""
        summary = self.results_text.get(1.0, tk.END).strip()
        if summary:
            self.root.clipboard_clear()
            self.root.clipboard_append(summary)
            messagebox.showinfo("Success", "Summary copied to clipboard!")
        else:
            messagebox.showwarning("Warning", "No summary to copy")

def main():
    root = tk.Tk()
    app = SimplePDFSummarizer(root)
    root.mainloop()

if __name__ == "__main__":
    main()

