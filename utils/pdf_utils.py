"""
CV Architect Pro - PDF Processing Utilities
Functions for extracting text from PDF and DOCX files,
creating PDFs, and handling document metadata.
"""

import os
import io
import re
from typing import Dict, Optional, Tuple, List, Any
from datetime import datetime


def extract_text_from_pdf(file_path: str) -> Tuple[str, Dict[str, Any]]:
    """
    Extract text and metadata from a PDF file.
    
    Args:
        file_path: Path to the PDF file
        
    Returns:
        Tuple of (extracted_text, metadata_dict)
    """
    text = ""
    metadata = {
        'filename': os.path.basename(file_path),
        'file_size_kb': 0,
        'num_pages': 0,
        'extraction_method': 'unknown',
        'success': False,
        'error': None,
    }
    
    # Get file size
    if os.path.exists(file_path):
        metadata['file_size_kb'] = round(os.path.getsize(file_path) / 1024, 1)
    
    # Try pdfplumber first (better formatting preservation)
    try:
        import pdfplumber
        
        with pdfplumber.open(file_path) as pdf:
            metadata['num_pages'] = len(pdf.pages)
            pages_text = []
            
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    pages_text.append(page_text)
            
            text = '\n\n'.join(pages_text)
            metadata['extraction_method'] = 'pdfplumber'
            metadata['success'] = True
            
    except ImportError:
        # Try PyPDF2 as fallback
        try:
            from PyPDF2 import PdfReader
            
            reader = PdfReader(file_path)
            metadata['num_pages'] = len(reader.pages)
            pages_text = []
            
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    pages_text.append(page_text)
            
            text = '\n\n'.join(pages_text)
            metadata['extraction_method'] = 'PyPDF2'
            metadata['success'] = True
            
        except ImportError:
            metadata['error'] = "No PDF library available. Install pdfplumber or PyPDF2."
        except Exception as e:
            metadata['error'] = f"PDF extraction failed: {str(e)}"
    
    except Exception as e:
        # Try PyPDF2 as fallback
        try:
            from PyPDF2 import PdfReader
            
            reader = PdfReader(file_path)
            metadata['num_pages'] = len(reader.pages)
            pages_text = []
            
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    pages_text.append(page_text)
            
            text = '\n\n'.join(pages_text)
            metadata['extraction_method'] = 'PyPDF2 (fallback)'
            metadata['success'] = True
            
        except Exception as e2:
            metadata['error'] = f"All extraction methods failed. pdfplumber: {str(e)}, PyPDF2: {str(e2)}"
    
    # Clean extracted text
    if text:
        text = clean_extracted_text(text)
        metadata['char_count'] = len(text)
        metadata['word_count'] = len(text.split())
    
    return text, metadata


def extract_text_from_docx(file_path: str) -> Tuple[str, Dict[str, Any]]:
    """
    Extract text and metadata from a DOCX file.
    
    Args:
        file_path: Path to the DOCX file
        
    Returns:
        Tuple of (extracted_text, metadata_dict)
    """
    text = ""
    metadata = {
        'filename': os.path.basename(file_path),
        'file_size_kb': 0,
        'extraction_method': 'python-docx',
        'success': False,
        'error': None,
    }
    
    if os.path.exists(file_path):
        metadata['file_size_kb'] = round(os.path.getsize(file_path) / 1024, 1)
    
    try:
        from docx import Document
        
        doc = Document(file_path)
        paragraphs = []
        
        for para in doc.paragraphs:
            if para.text.strip():
                # Preserve heading styles
                if para.style.name.startswith('Heading'):
                    paragraphs.append(f"\n{para.text.upper()}\n")
                else:
                    paragraphs.append(para.text)
        
        # Extract tables
        for table in doc.tables:
            for row in table.rows:
                row_text = ' | '.join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    paragraphs.append(row_text)
        
        text = '\n'.join(paragraphs)
        metadata['success'] = True
        metadata['char_count'] = len(text)
        metadata['word_count'] = len(text.split())
        metadata['num_paragraphs'] = len(doc.paragraphs)
        metadata['num_tables'] = len(doc.tables)
        
    except ImportError:
        metadata['error'] = "python-docx library not installed. Install: pip install python-docx"
    except Exception as e:
        metadata['error'] = f"DOCX extraction failed: {str(e)}"
    
    return text, metadata


def extract_text_from_txt(file_path: str) -> Tuple[str, Dict[str, Any]]:
    """
    Extract text from a plain text file.
    
    Args:
        file_path: Path to the text file
        
    Returns:
        Tuple of (extracted_text, metadata_dict)
    """
    metadata = {
        'filename': os.path.basename(file_path),
        'file_size_kb': 0,
        'extraction_method': 'text',
        'success': False,
        'error': None,
    }
    
    if os.path.exists(file_path):
        metadata['file_size_kb'] = round(os.path.getsize(file_path) / 1024, 1)
    
    try:
        # Try UTF-8 first
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
        
        metadata['success'] = True
        metadata['char_count'] = len(text)
        metadata['word_count'] = len(text.split())
        metadata['encoding'] = 'utf-8'
        
    except UnicodeDecodeError:
        try:
            # Try Latin-1 as fallback
            with open(file_path, 'r', encoding='latin-1') as f:
                text = f.read()
            
            metadata['success'] = True
            metadata['char_count'] = len(text)
            metadata['word_count'] = len(text.split())
            metadata['encoding'] = 'latin-1'
            
        except Exception as e:
            text = ""
            metadata['error'] = f"Text extraction failed: {str(e)}"
    
    except Exception as e:
        text = ""
        metadata['error'] = f"Text extraction failed: {str(e)}"
    
    return text, metadata


def clean_extracted_text(text: str) -> str:
    """
    Clean text extracted from PDFs and documents.
    
    Args:
        text: Raw extracted text
        
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    # Remove excessive newlines
    text = re.sub(r'\n{4,}', '\n\n\n', text)
    
    # Fix common PDF extraction artifacts
    text = re.sub(r'(\w)-\n(\w)', r'\1\2', text)  # Fix hyphenated words split across lines
    
    # Remove page numbers (common patterns)
    text = re.sub(r'\n\s*\d+\s*\n', '\n', text)
    text = re.sub(r'\nPage \d+ of \d+\n', '\n', text, flags=re.IGNORECASE)
    
    # Fix spaces after bullet points
    text = re.sub(r'([•●○▪▸►▻\-\*])([^\s])', r'\1 \2', text)
    
    # Normalize whitespace
    lines = [line.strip() for line in text.split('\n')]
    text = '\n'.join(lines)
    
    # Remove completely empty lines at start and end
    text = text.strip()
    
    return text


def extract_metadata(file_path: str) -> Dict[str, Any]:
    """
    Extract metadata from a document file.
    
    Args:
        file_path: Path to the document
        
    Returns:
        Dictionary of metadata
    """
    metadata = {
        'filename': os.path.basename(file_path),
        'extension': os.path.splitext(file_path)[1].lower(),
        'size_bytes': 0,
        'size_kb': 0,
        'created': None,
        'modified': None,
        'type': 'unknown',
    }
    
    if os.path.exists(file_path):
        stat = os.stat(file_path)
        metadata['size_bytes'] = stat.st_size
        metadata['size_kb'] = round(stat.st_size / 1024, 1)
        metadata['created'] = datetime.fromtimestamp(stat.st_ctime).isoformat()
        metadata['modified'] = datetime.fromtimestamp(stat.st_mtime).isoformat()
        
        ext = metadata['extension']
        if ext == '.pdf':
            metadata['type'] = 'PDF Document'
        elif ext in ['.docx', '.doc']:
            metadata['type'] = 'Word Document'
        elif ext == '.txt':
            metadata['type'] = 'Text File'
        elif ext == '.rtf':
            metadata['type'] = 'Rich Text Format'
    
    return metadata


def is_valid_pdf(file_path: str) -> bool:
    """
    Check if a file is a valid PDF.
    
    Args:
        file_path: Path to the file
        
    Returns:
        True if valid PDF, False otherwise
    """
    if not os.path.exists(file_path):
        return False
    
    try:
        with open(file_path, 'rb') as f:
            header = f.read(5)
            # PDF files start with %PDF-
            return header.startswith(b'%PDF-')
    except Exception:
        return False


def is_valid_docx(file_path: str) -> bool:
    """
    Check if a file is a valid DOCX.
    
    Args:
        file_path: Path to the file
        
    Returns:
        True if valid DOCX, False otherwise
    """
    if not os.path.exists(file_path):
        return False
    
    try:
        from docx import Document
        Document(file_path)
        return True
    except Exception:
        return False


def merge_pdfs(pdf_paths: List[str], output_path: str) -> bool:
    """
    Merge multiple PDF files into one.
    
    Args:
        pdf_paths: List of paths to PDF files
        output_path: Path for the merged output
        
    Returns:
        True if successful, False otherwise
    """
    try:
        from PyPDF2 import PdfMerger
        
        merger = PdfMerger()
        
        for pdf_path in pdf_paths:
            if os.path.exists(pdf_path):
                merger.append(pdf_path)
        
        merger.write(output_path)
        merger.close()
        
        return True
        
    except ImportError:
        print("PyPDF2 not installed. Install: pip install PyPDF2")
        return False
    except Exception as e:
        print(f"PDF merge failed: {e}")
        return False


def extract_text_from_upload(uploaded_file) -> Tuple[str, Dict[str, Any]]:
    """
    Extract text from a Streamlit uploaded file.
    
    Args:
        uploaded_file: Streamlit UploadedFile object
        
    Returns:
        Tuple of (extracted_text, metadata_dict)
    """
    # Save uploaded file temporarily
    temp_path = f"/tmp/{uploaded_file.name}"
    
    try:
        with open(temp_path, 'wb') as f:
            f.write(uploaded_file.getbuffer())
        
        ext = os.path.splitext(uploaded_file.name)[1].lower()
        
        if ext == '.pdf':
            text, metadata = extract_text_from_pdf(temp_path)
        elif ext in ['.docx', '.doc']:
            text, metadata = extract_text_from_docx(temp_path)
        elif ext in ['.txt', '.rtf']:
            text, metadata = extract_text_from_txt(temp_path)
        else:
            # Try reading as text
            text = uploaded_file.getvalue().decode('utf-8', errors='ignore')
            metadata = {
                'filename': uploaded_file.name,
                'extraction_method': 'raw_text',
                'success': True,
            }
        
        return text, metadata
        
    finally:
        # Clean up temp file
        if os.path.exists(temp_path):
            os.remove(temp_path)


def create_pdf_from_text(text: str, output_path: str, title: str = "Resume") -> bool:
    """
    Create a PDF from text content.
    
    Args:
        text: Text content
        output_path: Path for the output PDF
        title: Document title
        
    Returns:
        True if successful, False otherwise
    """
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from reportlab.lib.enums import TA_LEFT, TA_CENTER
        
        doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72,
            title=title,
        )
        
        styles = getSampleStyleSheet()
        story = []
        
        # Add content
        for line in text.split('\n'):
            if line.strip():
                if line.isupper() and len(line) < 50:
                    # Section header
                    story.append(Paragraph(line, styles['Heading2']))
                elif line.startswith('•') or line.startswith('-'):
                    # Bullet point
                    story.append(Paragraph(line, styles['BodyText']))
                else:
                    story.append(Paragraph(line, styles['Normal']))
                story.append(Spacer(1, 6))
        
        doc.build(story)
        return True
        
    except ImportError:
        print("reportlab not installed. Install: pip install reportlab")
        return False
    except Exception as e:
        print(f"PDF creation failed: {e}")
        return False