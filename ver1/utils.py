"""
Utility functions for the Summize application.
"""

import os
from pathlib import Path
import mimetypes


def validate_pdf_file(file_path: str) -> bool:
    """
    Validate if the file is a valid PDF.
    
    Args:
        file_path: Path to the file to validate
        
    Returns:
        True if valid PDF, False otherwise
    """
    if not os.path.exists(file_path):
        return False
    
    # Check file extension
    if not file_path.lower().endswith('.pdf'):
        return False
    
    # Check MIME type
    mime_type, _ = mimetypes.guess_type(file_path)
    if mime_type != 'application/pdf':
        return False
    
    # Try to read the file to check if it's not corrupted
    try:
        with open(file_path, 'rb') as file:
            # Check PDF header
            header = file.read(4)
            if header != b'%PDF':
                return False
            
            # Check if file is readable (basic check)
            file.seek(0, 2)  # Go to end
            file_size = file.tell()
            if file_size < 100:  # PDF should be at least 100 bytes
                return False
                
    except Exception:
        return False
    
    return True


def get_file_size_mb(file_path: str) -> float:
    """
    Get file size in megabytes.
    
    Args:
        file_path: Path to the file
        
    Returns:
        File size in MB
    """
    try:
        size_bytes = os.path.getsize(file_path)
        return size_bytes / (1024 * 1024)
    except Exception:
        return 0.0


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename for safe saving.
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    # Remove or replace invalid characters
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    
    # Remove leading/trailing spaces and dots
    filename = filename.strip(' .')
    
    # Ensure filename is not empty
    if not filename:
        filename = 'summary'
    
    return filename


def get_safe_output_path(input_path: str, suffix: str = "_summary") -> str:
    """
    Generate a safe output path for saving summaries.
    
    Args:
        input_path: Original PDF file path
        suffix: Suffix to add to the filename
        
    Returns:
        Safe output path
    """
    input_file = Path(input_path)
    output_name = input_file.stem + suffix + ".txt"
    output_name = sanitize_filename(output_name)
    return str(input_file.parent / output_name)


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        Formatted size string
    """
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"


def count_words(text: str) -> int:
    """
    Count words in text.
    
    Args:
        text: Input text
        
    Returns:
        Number of words
    """
    return len(text.split())


def count_sentences(text: str) -> int:
    """
    Count sentences in text.
    
    Args:
        text: Input text
        
    Returns:
        Number of sentences
    """
    import re
    # Simple sentence counting based on punctuation
    sentences = re.split(r'[.!?]+', text)
    return len([s for s in sentences if s.strip()])


def truncate_text(text: str, max_length: int = 100) -> str:
    """
    Truncate text to specified length with ellipsis.
    
    Args:
        text: Input text
        max_length: Maximum length
        
    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."
