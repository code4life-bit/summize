#!/usr/bin/env python3
"""
Demo script for Summize PDF Summarizer
Shows how to use the PDFSummarizer class programmatically.
"""

import os
import sys
from pdf_summarizer import PDFSummarizer


def demo_pdf_summarizer():
    """Demonstrate the PDF summarizer functionality."""
    
    print("📄 Summize PDF Summarizer Demo")
    print("=" * 40)
    
    # Initialize the summarizer
    summarizer = PDFSummarizer()
    
    # Get a PDF file from user input
    pdf_path = input("Enter the path to a PDF file (or press Enter to skip): ").strip()
    
    if not pdf_path:
        print("\nDemo skipped. To test the summarizer:")
        print("1. Place a PDF file in the current directory")
        print("2. Run this script again")
        print("3. Enter the PDF file path when prompted")
        return
    
    if not os.path.exists(pdf_path):
        print(f"Error: File '{pdf_path}' not found.")
        return
    
    if not pdf_path.lower().endswith('.pdf'):
        print("Error: Please provide a PDF file.")
        return
    
    try:
        print(f"\nProcessing: {os.path.basename(pdf_path)}")
        print("-" * 40)
        
        # Get document info
        try:
            info = summarizer.get_document_info(pdf_path)
            print(f"📊 Document Information:")
            print(f"   Pages: {info['num_pages']}")
            print(f"   Title: {info['title']}")
            print(f"   Author: {info['author']}")
            print()
        except Exception as e:
            print(f"Could not get document info: {e}")
            print()
        
        # Generate different types of summaries
        styles = [
            ("bullet", "Bullet Points"),
            ("paragraph", "Paragraph Format"),
            ("key_points", "Key Points Only")
        ]
        
        for style, style_name in styles:
            print(f"📝 Generating {style_name} Summary:")
            print("-" * 30)
            
            try:
                summary = summarizer.summarize_pdf(pdf_path, length_ratio=0.3, style=style)
                print(summary)
                print("\n" + "="*50 + "\n")
                
            except Exception as e:
                print(f"Error generating {style_name} summary: {e}")
                print()
        
        print("✅ Demo completed successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    demo_pdf_summarizer()
