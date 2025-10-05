# PDF Summarizer

A powerful desktop application that extracts text from PDF files and generates intelligent summaries using AI. The application features a user-friendly GUI built with tkinter and supports multiple summarization styles and lengths.

## Features

- **PDF Text Extraction**: Uses both `pdfplumber` and `PyPDF2` for robust text extraction from various PDF formats
- **AI-Powered Summarization**: Leverages OpenAI's GPT-3.5-turbo for intelligent text summarization
- **Multiple Summary Styles**: Choose from bullet points, paragraphs, or outline format
- **Adjustable Length**: Generate short, medium, or long summaries
- **User-Friendly GUI**: Clean, intuitive interface with progress indicators
- **Error Handling**: Comprehensive error handling with user-friendly messages
- **Copy to Clipboard**: Easy copying of generated summaries

## Requirements

- Python 3.7 or higher
- OpenAI API key (for AI summarization)
- Internet connection (for API calls)

## Installation

1. **Clone or download this repository**
   ```bash
   git clone <repository-url>
   cd pdf_summarizer
   ```

2. **Install required packages**
   ```bash
   pip install -r requirements.txt
   ```

3. **Get an OpenAI API key**
   - Visit [OpenAI's website](https://platform.openai.com/)
   - Create an account and generate an API key
   - Keep your API key secure and don't share it publicly

## Usage

1. **Run the application**
   ```bash
   python pdf_summarizer.py
   ```

2. **Configure your API key**
   - Enter your OpenAI API key in the "API Configuration" section
   - Click "Save" to store the key securely

3. **Select a PDF file**
   - Click "Browse" to select a PDF file from your computer
   - The application supports most PDF formats

4. **Choose summary options**
   - **Summary Length**: Choose between short, medium, or long summaries
   - **Summary Style**: Select bullet points, paragraph, or outline format

5. **Generate summary**
   - Click "Generate Summary" to process the PDF
   - Wait for the extraction and summarization to complete
   - View the results in the text area below

6. **Copy results**
   - Use the "Copy Summary" button to copy the generated summary to your clipboard

## File Structure

```
pdf_summarizer/
├── pdf_summarizer.py    # Main application file
├── requirements.txt     # Python dependencies
├── README.md           # This file
└── api_key.txt         # Stored API key (created after first use)
```

## Configuration

### API Key Storage
The application securely stores your OpenAI API key in a local `api_key.txt` file. This file is created automatically when you save your API key through the application interface.

### Summary Options

**Length Options:**
- **Short**: 2-3 sentences covering main points
- **Medium**: 4-6 sentences with comprehensive coverage
- **Long**: Detailed summary covering all major points

**Style Options:**
- **Bullet Points**: Easy-to-scan format with key points listed
- **Paragraph**: Flowing text format for readability
- **Outline**: Structured format with main topics and subtopics

## Troubleshooting

### Common Issues

1. **"No text could be extracted from the PDF"**
   - The PDF might be image-based (scanned document)
   - Try using OCR software to convert images to text first
   - Some PDFs have restricted text extraction

2. **"OpenAI API error"**
   - Check your internet connection
   - Verify your API key is correct and has sufficient credits
   - Ensure you have access to the GPT-3.5-turbo model

3. **Application won't start**
   - Make sure all required packages are installed: `pip install -r requirements.txt`
   - Check that you're using Python 3.7 or higher

4. **Slow processing**
   - Large PDFs with many pages may take longer to process
   - The application processes text in chunks to stay within API limits

### Performance Tips

- For very large PDFs, consider splitting them into smaller sections
- The application automatically limits text input to avoid API token limits
- Processing happens in a background thread to keep the UI responsive

## Privacy and Security

- Your PDF files are processed locally for text extraction
- Only the extracted text is sent to OpenAI for summarization
- Your API key is stored locally and never transmitted except to OpenAI
- No PDF files or summaries are stored permanently by the application

## Alternative: Local Summarization

If you prefer not to use OpenAI's API, you can modify the application to use local summarization methods. However, the quality of summaries will be significantly lower without AI assistance.

## Contributing

Feel free to submit issues, feature requests, or pull requests to improve this application.

## License

This project is open source and available under the MIT License.

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review the error messages in the application
3. Ensure your OpenAI API key is valid and has sufficient credits
4. Verify that your PDF file is not corrupted or password-protected

