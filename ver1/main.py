#!/usr/bin/env python3
"""
Summize - PDF Summarizer Application
A modern GUI application for extracting and summarizing PDF documents.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import os
from pathlib import Path
from pdf_summarizer import PDFSummarizer
from utils import validate_pdf_file, get_file_size_mb


class SummizeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Summize - PDF Summarizer")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')
        
        # Initialize PDF summarizer
        self.pdf_summarizer = PDFSummarizer()
        self.selected_file = None
        
        self.setup_ui()
        self.center_window()
    
    def center_window(self):
        """Center the window on the screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_ui(self):
        """Set up the user interface"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="📄 Summize", 
                               font=("Arial", 24, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # File selection frame
        file_frame = ttk.LabelFrame(main_frame, text="Select PDF File", padding="10")
        file_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        file_frame.columnconfigure(1, weight=1)
        
        self.file_label = ttk.Label(file_frame, text="No file selected")
        self.file_label.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 5))
        
        ttk.Button(file_frame, text="Browse", 
                  command=self.browse_file).grid(row=1, column=0, padx=(0, 10))
        
        # Summary options frame
        options_frame = ttk.LabelFrame(main_frame, text="Summary Options", padding="10")
        options_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Summary length
        ttk.Label(options_frame, text="Summary Length:").grid(row=0, column=0, sticky=tk.W)
        self.length_var = tk.StringVar(value="Medium")
        length_combo = ttk.Combobox(options_frame, textvariable=self.length_var, 
                                   values=["Short", "Medium", "Long"], state="readonly")
        length_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(10, 0))
        
        # Summary style
        ttk.Label(options_frame, text="Summary Style:").grid(row=1, column=0, sticky=tk.W, pady=(10, 0))
        self.style_var = tk.StringVar(value="Bullet Points")
        style_combo = ttk.Combobox(options_frame, textvariable=self.style_var,
                                  values=["Bullet Points", "Paragraph", "Key Points Only"], 
                                  state="readonly")
        style_combo.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=(10, 0))
        
        options_frame.columnconfigure(1, weight=1)
        
        # Process button
        self.process_btn = ttk.Button(main_frame, text="📝 Generate Summary", 
                                     command=self.process_pdf, style="Accent.TButton")
        self.process_btn.grid(row=3, column=0, columnspan=3, pady=(0, 10))
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Results frame
        results_frame = ttk.LabelFrame(main_frame, text="Summary Results", padding="10")
        results_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)
        
        # Text area for results
        self.results_text = scrolledtext.ScrolledText(results_frame, height=15, 
                                                     wrap=tk.WORD, state=tk.DISABLED)
        self.results_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Buttons frame
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.grid(row=6, column=0, columnspan=3, pady=(10, 0))
        
        ttk.Button(buttons_frame, text="💾 Save Summary", 
                  command=self.save_summary).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(buttons_frame, text="🗑️ Clear", 
                  command=self.clear_results).pack(side=tk.LEFT)
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, 
                              relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
    
    def browse_file(self):
        """Open file dialog to select PDF file"""
        file_path = filedialog.askopenfilename(
            title="Select PDF File",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        
        if file_path:
            if validate_pdf_file(file_path):
                self.selected_file = file_path
                file_name = os.path.basename(file_path)
                file_size = get_file_size_mb(file_path)
                self.file_label.config(text=f"📁 {file_name} ({file_size:.1f} MB)")
                self.status_var.set(f"File selected: {file_name}")
            else:
                messagebox.showerror("Error", "Invalid PDF file. Please select a valid PDF.")
    
    def process_pdf(self):
        """Process the selected PDF file"""
        if not self.selected_file:
            messagebox.showwarning("Warning", "Please select a PDF file first.")
            return
        
        # Start processing in a separate thread
        self.process_btn.config(state=tk.DISABLED)
        self.progress.start()
        self.status_var.set("Processing PDF...")
        
        thread = threading.Thread(target=self._process_pdf_thread)
        thread.daemon = True
        thread.start()
    
    def _process_pdf_thread(self):
        """Process PDF in background thread"""
        try:
            # Get summary options
            length_map = {"Short": 0.3, "Medium": 0.5, "Long": 0.7}
            style_map = {"Bullet Points": "bullet", "Paragraph": "paragraph", "Key Points Only": "key_points"}
            
            length_ratio = length_map[self.length_var.get()]
            style = style_map[self.style_var.get()]
            
            # Process the PDF
            summary = self.pdf_summarizer.summarize_pdf(
                self.selected_file, 
                length_ratio=length_ratio,
                style=style
            )
            
            # Update UI in main thread
            self.root.after(0, self._update_results, summary)
            
        except Exception as e:
            self.root.after(0, self._show_error, str(e))
    
    def _update_results(self, summary):
        """Update results in the main thread"""
        self.progress.stop()
        self.process_btn.config(state=tk.NORMAL)
        self.status_var.set("Summary generated successfully!")
        
        # Clear and update results
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(1.0, summary)
        self.results_text.config(state=tk.DISABLED)
    
    def _show_error(self, error_message):
        """Show error message in the main thread"""
        self.progress.stop()
        self.process_btn.config(state=tk.NORMAL)
        self.status_var.set("Error occurred during processing")
        messagebox.showerror("Error", f"Failed to process PDF:\n{error_message}")
    
    def save_summary(self):
        """Save summary to text file"""
        content = self.results_text.get(1.0, tk.END).strip()
        if not content:
            messagebox.showwarning("Warning", "No summary to save.")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Save Summary",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                messagebox.showinfo("Success", f"Summary saved to {os.path.basename(file_path)}")
                self.status_var.set(f"Summary saved to {os.path.basename(file_path)}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save file:\n{str(e)}")
    
    def clear_results(self):
        """Clear all results and reset the application"""
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        self.results_text.config(state=tk.DISABLED)
        self.status_var.set("Ready")


def main():
    """Main function to run the application"""
    root = tk.Tk()
    
    # Configure style
    style = ttk.Style()
    style.theme_use('clam')
    
    # Configure accent button style
    style.configure('Accent.TButton', font=('Arial', 10, 'bold'))
    
    app = SummizeApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
