"""
Resume Parser Module
Extracts text from PDF and DOCX files
"""

import os
from pdfminer.high_level import extract_text as extract_pdf_text
from pdfminer.layout import LAParams
import docx
import logging

logger = logging.getLogger(__name__)


def extract_text(file_path: str) -> str:
    """
    Extract text from resume file (PDF or DOCX)
    
    Args:
        file_path: Path to resume file
    
    Returns:
        Extracted text as string
    
    Raises:
        ValueError: If file type is not supported
        Exception: If extraction fails
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    # Get file extension
    _, file_extension = os.path.splitext(file_path)
    file_extension = file_extension.lower()
    
    try:
        if file_extension == '.pdf':
            return extract_text_from_pdf(file_path)
        elif file_extension == '.docx':
            return extract_text_from_docx(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_extension}")
    
    except Exception as e:
        logger.error(f"Error extracting text from {file_path}: {str(e)}")
        raise


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract text from PDF file using pdfminer.six
    
    Args:
        pdf_path: Path to PDF file
    
    Returns:
        Extracted text
    """
    try:
        # Configure layout parameters for better text extraction
        laparams = LAParams(
            line_margin=0.5,
            word_margin=0.1,
            char_margin=2.0,
            boxes_flow=0.5
        )
        
        # Extract text
        text = extract_pdf_text(
            pdf_path,
            laparams=laparams
        )
        
        # Clean extracted text
        text = clean_text(text)
        
        logger.info(f"Successfully extracted {len(text)} characters from PDF")
        return text
    
    except Exception as e:
        logger.error(f"Error extracting PDF text: {str(e)}")
        raise Exception(f"Failed to extract text from PDF: {str(e)}")


def extract_text_from_docx(docx_path: str) -> str:
    """
    Extract text from DOCX file using python-docx
    
    Args:
        docx_path: Path to DOCX file
    
    Returns:
        Extracted text
    """
    try:
        # Load document
        doc = docx.Document(docx_path)
        
        # Extract text from paragraphs
        paragraphs = [paragraph.text for paragraph in doc.paragraphs]
        
        # Extract text from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    paragraphs.append(cell.text)
        
        # Combine all text
        text = '\n'.join(paragraphs)
        
        # Clean extracted text
        text = clean_text(text)
        
        logger.info(f"Successfully extracted {len(text)} characters from DOCX")
        return text
    
    except Exception as e:
        logger.error(f"Error extracting DOCX text: {str(e)}")
        raise Exception(f"Failed to extract text from DOCX: {str(e)}")


def clean_text(text: str) -> str:
    """
    Clean and normalize extracted text
    
    Args:
        text: Raw extracted text
    
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    # Remove excessive whitespace
    lines = [line.strip() for line in text.split('\n')]
    lines = [line for line in lines if line]
    
    # Join lines with single newline
    cleaned_text = '\n'.join(lines)
    
    # Remove multiple spaces
    import re
    cleaned_text = re.sub(r' +', ' ', cleaned_text)
    
    return cleaned_text


# Test function
def test_extraction():
    """
    Test text extraction
    """
    import sys
    
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
        print(f"Testing extraction on: {file_path}")
        
        try:
            text = extract_text(file_path)
            print(f"\nExtracted Text ({len(text)} characters):")
            print("=" * 50)
            print(text[:500])  # Print first 500 characters
            print("=" * 50)
        except Exception as e:
            print(f"Error: {str(e)}")
    else:
        print("Usage: python resume_parser.py <path_to_resume>")


if __name__ == "__main__":
    test_extraction()