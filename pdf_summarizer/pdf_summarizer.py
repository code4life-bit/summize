import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import PyPDF2
import pdfplumber
import openai
import os
import threading
from typing import Optional, List
import json

class PDFSummarizer:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Summarizer")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')
        
        # OpenAI API key (user will need to set this)
        self.api_key = None
        self.client = None
        
        self.setup_ui()
        self.load_api_key()
    
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # API Key section
        api_frame = ttk.LabelFrame(main_frame, text="OpenAI API Configuration", padding="5")
        api_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(api_frame, text="API Key:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.api_key_var = tk.StringVar()
        api_entry = ttk.Entry(api_frame, textvariable=self.api_key_var, show="*", width=50)
        api_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(api_frame, text="Save", command=self.save_api_key).grid(row=0, column=2)
        
        # File selection section
        file_frame = ttk.LabelFrame(main_frame, text="PDF File Selection", padding="5")
        file_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        file_frame.columnconfigure(1, weight=1)
        
        ttk.Label(file_frame, text="PDF File:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.file_path_var = tk.StringVar()
        file_entry = ttk.Entry(file_frame, textvariable=self.file_path_var, state="readonly")
        file_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(file_frame, text="Browse", command=self.browse_file).grid(row=0, column=2)
        
        # Summary options
        options_frame = ttk.LabelFrame(main_frame, text="Summary Options", padding="5")
        options_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(options_frame, text="Summary Length:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.length_var = tk.StringVar(value="medium")
        length_combo = ttk.Combobox(options_frame, textvariable=self.length_var, 
                                  values=["short", "medium", "long"], state="readonly", width=15)
        length_combo.grid(row=0, column=1, sticky=tk.W, padx=(0, 20))
        
        ttk.Label(options_frame, text="Summary Style:").grid(row=0, column=2, sticky=tk.W, padx=(0, 5))
        self.style_var = tk.StringVar(value="bullet_points")
        style_combo = ttk.Combobox(options_frame, textvariable=self.style_var,
                                 values=["bullet_points", "paragraph", "outline"], state="readonly", width=15)
        style_combo.grid(row=0, column=3, sticky=tk.W)
        
        # Process button
        self.process_btn = ttk.Button(main_frame, text="Generate Summary", 
                                    command=self.process_pdf, state="disabled")
        self.process_btn.grid(row=3, column=0, columnspan=2, pady=(0, 10))
        
        # Progress bar
        self.progress_var = tk.StringVar(value="Ready")
        ttk.Label(main_frame, textvariable=self.progress_var).grid(row=4, column=0, columnspan=2, pady=(0, 5))
        
        self.progress_bar = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress_bar.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Results section
        results_frame = ttk.LabelFrame(main_frame, text="Summary Results", padding="5")
        results_frame.grid(row=6, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)
        
        self.results_text = scrolledtext.ScrolledText(results_frame, height=15, wrap=tk.WORD)
        self.results_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Copy button
        ttk.Button(results_frame, text="Copy Summary", command=self.copy_summary).grid(row=1, column=0, pady=(5, 0))
    
    def load_api_key(self):
        """Load API key from file if it exists"""
        try:
            if os.path.exists("api_key.txt"):
                with open("api_key.txt", "r") as f:
                    self.api_key = f.read().strip()
                    self.api_key_var.set(self.api_key)
                    self.setup_openai_client()
        except Exception as e:
            print(f"Error loading API key: {e}")
    
    def save_api_key(self):
        """Save API key to file"""
        api_key = self.api_key_var.get().strip()
        if api_key:
            try:
                with open("api_key.txt", "w") as f:
                    f.write(api_key)
                self.api_key = api_key
                self.setup_openai_client()
                messagebox.showinfo("Success", "API key saved successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save API key: {e}")
        else:
            messagebox.showwarning("Warning", "Please enter a valid API key")
    
    def setup_openai_client(self):
        """Setup OpenAI client"""
        if self.api_key:
            try:
                openai.api_key = self.api_key
                self.client = openai.OpenAI(api_key=self.api_key)
                self.update_process_button_state()
            except Exception as e:
                print(f"Error setting up OpenAI client: {e}")
    
    def browse_file(self):
        """Browse for PDF file"""
        file_path = filedialog.askopenfilename(
            title="Select PDF File",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if file_path:
            self.file_path_var.set(file_path)
            self.update_process_button_state()
    
    def update_process_button_state(self):
        """Update the state of the process button"""
        has_file = bool(self.file_path_var.get())
        has_api_key = bool(self.api_key)
        self.process_btn.config(state="normal" if has_file and has_api_key else "disabled")
    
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
    
    def create_summary_prompt(self, text: str, length: str, style: str) -> str:
        """Create a prompt for summarization"""
        length_instructions = {
            "short": "Create a brief summary in 2-3 sentences",
            "medium": "Create a comprehensive summary in 4-6 sentences",
            "long": "Create a detailed summary covering all major points"
        }
        
        style_instructions = {
            "bullet_points": "Format the summary as bullet points",
            "paragraph": "Format the summary as flowing paragraphs",
            "outline": "Format the summary as a structured outline with main topics and subtopics"
        }
        
        prompt = f"""
Please analyze the following text and {length_instructions[length]}. 
{style_instructions[style]}.

Focus on:
- Main topics and key points
- Important conclusions or findings
- Critical information that readers should know

Text to summarize:
{text[:8000]}  # Limit text to avoid token limits
"""
        return prompt
    
    def generate_summary(self, text: str) -> str:
        """Generate summary using OpenAI API"""
        if not self.client:
            raise Exception("OpenAI client not initialized")
        
        length = self.length_var.get()
        style = self.style_var.get()
        prompt = self.create_summary_prompt(text, length, style)
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that creates clear, accurate, and well-structured summaries of documents."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.3
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise Exception(f"OpenAI API error: {e}")
    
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
                summary = self.generate_summary(text)
                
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
    app = PDFSummarizer(root)
    root.mainloop()

if __name__ == "__main__":
    main()

