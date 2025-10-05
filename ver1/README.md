# 📄 Summize - PDF Summarizer

A modern, user-friendly PDF summarizer application built with Python and Tkinter. Summize helps you quickly extract and summarize key information from PDF documents using advanced natural language processing techniques.

## ✨ Features

- **Easy-to-use GUI**: Clean and intuitive interface for all users
- **Multiple Summary Styles**: 
  - Bullet Points
  - Paragraph Format
  - Key Points Only
- **Adjustable Summary Length**: Short, Medium, or Long summaries
- **Smart Text Processing**: Advanced NLP techniques for accurate summarization
- **File Validation**: Ensures only valid PDF files are processed
- **Export Options**: Save summaries as text files
- **Progress Tracking**: Real-time processing feedback
- **Error Handling**: Comprehensive error messages and validation

## 🚀 Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

### Setup

1. **Clone or download the project files**
   ```bash
   # If you have git installed
   git clone <repository-url>
   cd summize
   
   # Or simply download and extract the files to a folder named 'summize'
   ```

2. **Install required dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python main.py
   ```

## 📖 Usage

### Starting the Application

1. Navigate to the `summize` directory
2. Run `python main.py`
3. The Summize GUI will open

### Using Summize

1. **Select a PDF File**
   - Click the "Browse" button
   - Choose a PDF file from your computer
   - The file information will be displayed

2. **Choose Summary Options**
   - **Summary Length**: Select Short (30%), Medium (50%), or Long (70%) of original content
   - **Summary Style**: Choose between:
     - Bullet Points: Clean, organized list format
     - Paragraph: Flowing text format
     - Key Points Only: Focused on most important terms

3. **Generate Summary**
   - Click "Generate Summary"
   - Wait for processing to complete
   - View results in the text area

4. **Save Results** (Optional)
   - Click "Save Summary" to export as a text file
   - Choose your preferred location and filename

5. **Clear Results**
   - Click "Clear" to reset and start over

## 🔧 Technical Details

### Dependencies

- **PyPDF2**: PDF text extraction
- **NLTK**: Natural language processing for text analysis
- **Tkinter**: GUI framework (included with Python)

### Algorithm

Summize uses a sophisticated text summarization algorithm that:

1. **Extracts text** from PDF using PyPDF2
2. **Cleans and preprocesses** the text
3. **Calculates sentence importance** using TF-IDF scoring
4. **Ranks sentences** by relevance and importance
5. **Generates summaries** in your preferred style and length

### File Structure

```
summize/
├── main.py              # Main application GUI
├── pdf_summarizer.py    # Core summarization logic
├── utils.py             # Utility functions
├── requirements.txt     # Dependencies
└── README.md           # This file
```

## 🛠️ Troubleshooting

### Common Issues

**"No text could be extracted from the PDF"**
- The PDF might be image-based (scanned document)
- Try using OCR software to convert images to text first
- Ensure the PDF is not corrupted

**"Invalid PDF file"**
- Check that the file is actually a PDF
- Ensure the file is not corrupted
- Try opening the PDF in another application first

**"Failed to process PDF"**
- Ensure you have sufficient disk space
- Check that the PDF is not password-protected
- Verify file permissions

### Performance Tips

- **Large PDFs**: Processing time increases with file size
- **Text-heavy PDFs**: Work best for summarization
- **Image-based PDFs**: May not work well without OCR

## 🔒 Privacy & Security

- **Local Processing**: All processing happens on your computer
- **No Data Upload**: Your PDFs never leave your device
- **No Internet Required**: Works completely offline after installation

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues, feature requests, or pull requests.

## 📞 Support

If you encounter any issues or have questions:

1. Check the troubleshooting section above
2. Review the error messages in the application
3. Ensure all dependencies are properly installed
4. Try with a different PDF file

---

**Enjoy using Summize to quickly understand and summarize your PDF documents!** 🎉
