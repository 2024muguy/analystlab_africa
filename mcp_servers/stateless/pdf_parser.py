"""
CV Architect Pro - PDF Parser MCP Server
Stateless server for extracting text and metadata from PDF documents.

Handles:
- PDF text extraction with multiple backends (pdfplumber, PyPDF2)
- DOCX text extraction
- Plain text file reading
- Streamlit UploadedFile processing
- Metadata extraction
- Text cleaning and normalization
"""

import os
import re
import io
import logging
from typing import Dict, Any, Tuple, Optional, List
from dataclasses import dataclass, field
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class ParsedDocument:
    """Structured result from document parsing."""
    text: str
    metadata: Dict[str, Any]
    pages: List[str] = field(default_factory=list)
    sections: Dict[str, str] = field(default_factory=dict)
    success: bool = True
    error: Optional[str] = None
    parse_time_ms: float = 0.0


class PDFParserServer:
    """
    Stateless MCP server for document parsing.
    
    Provides unified interface for extracting text from:
    - PDF files (.pdf)
    - Word documents (.docx, .doc)
    - Plain text files (.txt, .rtf, .md)
    - Streamlit uploaded file objects
    
    Each invocation is independent with no stored state.
    """
    
    SUPPORTED_EXTENSIONS = {'.pdf', '.docx', '.doc', '.txt', '.rtf', '.md'}
    MAX_FILE_SIZE_MB = 20
    MAX_PAGES = 100
    
    @classmethod
    def parse(cls, input_source: Any) -> ParsedDocument:
        """
        Parse a document from various input sources.
        
        Args:
            input_source: File path (str), bytes, or Streamlit UploadedFile
            
        Returns:
            ParsedDocument with extracted text and metadata
        """
        import time
        start_time = time.time()
        
        try:
            # Determine input type and route to appropriate parser
            if isinstance(input_source, str) and os.path.exists(input_source):
                result = cls._parse_file_path(input_source)
            elif hasattr(input_source, 'getbuffer') and hasattr(input_source, 'name'):
                result = cls._parse_uploaded_file(input_source)
            elif isinstance(input_source, bytes):
                result = cls._parse_bytes(input_source)
            elif isinstance(input_source, str):
                result = cls._parse_raw_text(input_source)
            else:
                return ParsedDocument(
                    text="",
                    metadata={},
                    success=False,
                    error=f"Unsupported input type: {type(input_source)}"
                )
            
            result.parse_time_ms = (time.time() - start_time) * 1000
            
            # Post-process extracted text
            if result.success and result.text:
                result.text = cls._clean_extracted_text(result.text)
                result.sections = cls._identify_sections(result.text)
            
            return result
            
        except Exception as e:
            logger.error(f"Parse failed: {e}", exc_info=True)
            return ParsedDocument(
                text="",
                metadata={},
                success=False,
                error=str(e),
                parse_time_ms=(time.time() - start_time) * 1000
            )
    
    @classmethod
    def _parse_file_path(cls, file_path: str) -> ParsedDocument:
        """Parse a document from a file path."""
        if not os.path.exists(file_path):
            return ParsedDocument(text="", metadata={}, success=False, error="File not found")
        
        # Check file size
        size_mb = os.path.getsize(file_path) / (1024 * 1024)
        if size_mb > cls.MAX_FILE_SIZE_MB:
            return ParsedDocument(
                text="", metadata={}, success=False,
                error=f"File too large: {size_mb:.1f}MB (max {cls.MAX_FILE_SIZE_MB}MB)"
            )
        
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext == '.pdf':
            return cls._parse_pdf(file_path)
        elif ext in ['.docx', '.doc']:
            return cls._parse_docx(file_path)
        elif ext in ['.txt', '.rtf', '.md']:
            return cls._parse_text_file(file_path)
        else:
            return ParsedDocument(
                text="", metadata={}, success=False,
                error=f"Unsupported file type: {ext}"
            )
    
    @classmethod
    def _parse_uploaded_file(cls, uploaded_file) -> ParsedDocument:
        """Parse a Streamlit UploadedFile object."""
        # Save to temporary file
        import tempfile
        temp_dir = tempfile.mkdtemp()
        temp_path = os.path.join(temp_dir, uploaded_file.name)
        
        try:
            with open(temp_path, 'wb') as f:
                f.write(uploaded_file.getbuffer())
            
            result = cls._parse_file_path(temp_path)
            result.metadata['original_filename'] = uploaded_file.name
            result.metadata['file_size_kb'] = round(uploaded_file.size / 1024, 1)
            
            return result
            
        finally:
            # Cleanup temp file
            if os.path.exists(temp_path):
                os.remove(temp_path)
            if os.path.exists(temp_dir):
                os.rmdir(temp_dir)
    
    @classmethod
    def _parse_bytes(cls, data: bytes, filename: str = "document.pdf") -> ParsedDocument:
        """Parse document from bytes."""
        import tempfile
        temp_dir = tempfile.mkdtemp()
        temp_path = os.path.join(temp_dir, filename)
        
        try:
            with open(temp_path, 'wb') as f:
                f.write(data)
            
            return cls._parse_file_path(temp_path)
            
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
            if os.path.exists(temp_dir):
                os.rmdir(temp_dir)
    
    @classmethod
    def _parse_raw_text(cls, text: str) -> ParsedDocument:
        """Process raw text input."""
        return ParsedDocument(
            text=text,
            metadata={
                'source': 'raw_text',
                'char_count': len(text),
                'word_count': len(text.split()),
                'parsed_at': datetime.now().isoformat(),
            },
            success=True
        )
    
    @classmethod
    def _parse_pdf(cls, file_path: str) -> ParsedDocument:
        """Extract text from PDF using multiple backends."""
        metadata = {
            'filename': os.path.basename(file_path),
            'file_type': 'pdf',
            'file_size_kb': round(os.path.getsize(file_path) / 1024, 1),
        }
        
        # Try pdfplumber first (better formatting preservation)
        try:
            import pdfplumber
            
            with pdfplumber.open(file_path) as pdf:
                if len(pdf.pages) > cls.MAX_PAGES:
                    return ParsedDocument(
                        text="", metadata=metadata, success=False,
                        error=f"PDF has {len(pdf.pages)} pages (max {cls.MAX_PAGES})"
                    )
                
                metadata['num_pages'] = len(pdf.pages)
                metadata['extraction_method'] = 'pdfplumber'
                
                pages_text = []
                for i, page in enumerate(pdf.pages):
                    page_text = page.extract_text()
                    if page_text:
                        pages_text.append(page_text)
                
                # Extract PDF metadata
                if pdf.metadata:
                    for key, value in pdf.metadata.items():
                        if value and not key.startswith('/'):
                            clean_key = key.strip('/').lower()
                            metadata[clean_key] = str(value)
                
                text = '\n\n'.join(pages_text)
                
                return ParsedDocument(
                    text=text,
                    metadata=metadata,
                    pages=pages_text,
                    success=True
                )
                
        except ImportError:
            logger.warning("pdfplumber not installed, trying PyPDF2")
        except Exception as e:
            logger.warning(f"pdfplumber extraction failed: {e}, trying PyPDF2")
        
        # Fallback to PyPDF2
        try:
            from PyPDF2 import PdfReader
            
            reader = PdfReader(file_path)
            
            if len(reader.pages) > cls.MAX_PAGES:
                return ParsedDocument(
                    text="", metadata=metadata, success=False,
                    error=f"PDF has {len(reader.pages)} pages (max {cls.MAX_PAGES})"
                )
            
            metadata['num_pages'] = len(reader.pages)
            metadata['extraction_method'] = 'PyPDF2'
            
            pages_text = []
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    pages_text.append(page_text)
            
            # Extract document info
            if reader.metadata:
                for key, value in reader.metadata.items():
                    if value:
                        clean_key = key.strip('/').lower()
                        metadata[clean_key] = str(value)
            
            text = '\n\n'.join(pages_text)
            
            return ParsedDocument(
                text=text,
                metadata=metadata,
                pages=pages_text,
                success=True
            )
            
        except ImportError:
            return ParsedDocument(
                text="", metadata=metadata, success=False,
                error="No PDF library available. Install pdfplumber or PyPDF2."
            )
        except Exception as e:
            return ParsedDocument(
                text="", metadata=metadata, success=False,
                error=f"PDF extraction failed: {str(e)}"
            )
    
    @classmethod
    def _parse_docx(cls, file_path: str) -> ParsedDocument:
        """Extract text from DOCX files."""
        metadata = {
            'filename': os.path.basename(file_path),
            'file_type': 'docx',
            'file_size_kb': round(os.path.getsize(file_path) / 1024, 1),
            'extraction_method': 'python-docx',
        }
        
        try:
            from docx import Document
            
            doc = Document(file_path)
            paragraphs = []
            
            # Extract paragraphs
            for para in doc.paragraphs:
                if para.text.strip():
                    style_name = para.style.name if para.style else ''
                    
                    if 'Heading' in style_name:
                        paragraphs.append(f"\n{para.text.upper()}\n")
                    elif para.text.startswith('•') or para.text.startswith('-'):
                        paragraphs.append(f"  {para.text}")
                    else:
                        paragraphs.append(para.text)
            
            # Extract tables
            table_count = 0
            for table in doc.tables:
                table_count += 1
                paragraphs.append(f"\n--- TABLE {table_count} ---")
                for row in table.rows:
                    row_text = ' | '.join(
                        cell.text.strip() for cell in row.cells if cell.text.strip()
                    )
                    if row_text:
                        paragraphs.append(row_text)
                paragraphs.append(f"--- END TABLE {table_count} ---\n")
            
            text = '\n'.join(paragraphs)
            metadata['num_paragraphs'] = len(doc.paragraphs)
            metadata['num_tables'] = table_count
            metadata['char_count'] = len(text)
            metadata['word_count'] = len(text.split())
            
            return ParsedDocument(
                text=text,
                metadata=metadata,
                success=True
            )
            
        except ImportError:
            return ParsedDocument(
                text="", metadata=metadata, success=False,
                error="python-docx not installed. Install: pip install python-docx"
            )
        except Exception as e:
            return ParsedDocument(
                text="", metadata=metadata, success=False,
                error=f"DOCX extraction failed: {str(e)}"
            )
    
    @classmethod
    def _parse_text_file(cls, file_path: str) -> ParsedDocument:
        """Read plain text files with encoding detection."""
        metadata = {
            'filename': os.path.basename(file_path),
            'file_type': os.path.splitext(file_path)[1].lower(),
            'file_size_kb': round(os.path.getsize(file_path) / 1024, 1),
            'extraction_method': 'text_read',
        }
        
        # Try multiple encodings
        encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    text = f.read()
                
                metadata['encoding'] = encoding
                metadata['char_count'] = len(text)
                metadata['word_count'] = len(text.split())
                
                return ParsedDocument(
                    text=text,
                    metadata=metadata,
                    success=True
                )
                
            except UnicodeDecodeError:
                continue
            except Exception as e:
                return ParsedDocument(
                    text="", metadata=metadata, success=False,
                    error=f"Failed to read file: {str(e)}"
                )
        
        return ParsedDocument(
            text="", metadata=metadata, success=False,
            error="Could not determine file encoding"
        )
    
    @classmethod
    def _clean_extracted_text(cls, text: str) -> str:
        """Clean and normalize extracted text."""
        if not text:
            return ""
        
        # Fix hyphenated words split across lines
        text = re.sub(r'(\w+)-\n(\w+)', r'\1\2', text)
        
        # Remove excessive newlines
        text = re.sub(r'\n{4,}', '\n\n\n', text)
        
        # Remove page numbers
        text = re.sub(r'\n\s*\d+\s*\n', '\n', text)
        text = re.sub(r'\nPage \d+ of \d+\n', '\n', text, flags=re.IGNORECASE)
        
        # Fix spaces after bullet points
        text = re.sub(r'([•●○▪▸►▻\-\*])([^\s])', r'\1 \2', text)
        
        # Normalize whitespace per line
        lines = []
        for line in text.split('\n'):
            lines.append(line.strip())
        
        text = '\n'.join(lines)
        
        # Remove empty lines at start and end
        return text.strip()
    
    @classmethod
    def _identify_sections(cls, text: str) -> Dict[str, str]:
        """Identify major sections in the resume."""
        sections = {}
        
        section_patterns = [
            (r'(?:PROFESSIONAL\s+)?SUMMARY|PROFILE|OBJECTIVE', 'summary'),
            (r'EXPERIENCE|WORK\s+(?:EXPERIENCE|HISTORY)|EMPLOYMENT|PROFESSIONAL\s+(?:EXPERIENCE|BACKGROUND)', 'experience'),
            (r'EDUCATION|ACADEMIC\s+(?:BACKGROUND|QUALIFICATIONS|HISTORY)', 'education'),
            (r'SKILLS|CORE\s+COMPETENCIES|TECHNICAL\s+SKILLS|EXPERTISE|TECHNOLOGIES', 'skills'),
            (r'CERTIFICATIONS?|LICENSES?|CREDENTIALS?', 'certifications'),
            (r'PROJECTS?|PORTFOLIO', 'projects'),
            (r'PUBLICATIONS?|RESEARCH|PAPERS?', 'publications'),
            (r'AWARDS?|HONORS?|ACHIEVEMENTS?|RECOGNITION', 'awards'),
            (r'LANGUAGES?', 'languages'),
            (r'VOLUNTEER|COMMUNITY|EXTRACURRICULAR', 'volunteer'),
        ]
        
        lines = text.split('\n')
        current_section = 'header'
        current_content = []
        
        for line in lines:
            line_stripped = line.strip()
            line_upper = line_stripped.upper().rstrip(':')
            
            # Check if this line is a section header
            found_section = None
            for pattern, section_name in section_patterns:
                if re.match(f'^{pattern}$', line_upper, re.IGNORECASE):
                    found_section = section_name
                    break
            
            if found_section:
                # Save previous section
                if current_content:
                    sections[current_section] = '\n'.join(current_content).strip()
                current_section = found_section
                current_content = []
            else:
                current_content.append(line_stripped)
        
        # Save last section
        if current_content:
            sections[current_section] = '\n'.join(current_content).strip()
        
        return sections
    
    @classmethod
    def get_supported_formats(cls) -> List[str]:
        """Get list of supported file formats."""
        return list(cls.SUPPORTED_EXTENSIONS)
    
    @classmethod
    def validate_file(cls, file_path: str) -> Tuple[bool, Optional[str]]:
        """Validate a file before parsing."""
        if not os.path.exists(file_path):
            return False, "File does not exist"
        
        ext = os.path.splitext(file_path)[1].lower()
        if ext not in cls.SUPPORTED_EXTENSIONS:
            return False, f"Unsupported format: {ext}. Supported: {', '.join(cls.SUPPORTED_EXTENSIONS)}"
        
        size_mb = os.path.getsize(file_path) / (1024 * 1024)
        if size_mb > cls.MAX_FILE_SIZE_MB:
            return False, f"File too large: {size_mb:.1f}MB (max {cls.MAX_FILE_SIZE_MB}MB)"
        
        return True, None