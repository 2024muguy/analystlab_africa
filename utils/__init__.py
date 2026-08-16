"""Utility functions for CV Architect Pro."""
"""
CV Architect Pro - Utility Functions
Utility package initialization for text processing, PDF handling, validation, and export.
"""

from .text_processing import (
    clean_text,
    extract_sections,
    extract_skills,
    extract_email,
    extract_phone,
    extract_linkedin,
    count_words,
    estimate_reading_time,
    normalize_whitespace,
    remove_special_characters,
)

from .validators import (
    validate_email,
    validate_phone,
    validate_url,
    validate_resume_length,
    validate_job_description,
    sanitize_input,
    validate_file_upload,
)

from .pdf_utils import (
    extract_text_from_pdf,
    extract_text_from_docx,
    extract_text_from_txt,
    extract_text_from_upload,
    extract_metadata,
    merge_pdfs,
    is_valid_pdf,
    is_valid_docx,
    clean_extracted_text,
    create_pdf_from_text,
)

from .exporters import (
    export_to_txt,
    export_to_json,
    export_to_markdown,
    export_to_html,
    export_to_latex,
    export_resume_package,
    get_export_summary,
)

__all__ = [
    # Text Processing
    'clean_text',
    'extract_sections',
    'extract_skills',
    'extract_email',
    'extract_phone',
    'extract_linkedin',
    'count_words',
    'estimate_reading_time',
    'normalize_whitespace',
    'remove_special_characters',
    
    # Validators
    'validate_email',
    'validate_phone',
    'validate_url',
    'validate_resume_length',
    'validate_job_description',
    'sanitize_input',
    'validate_file_upload',
    
    # PDF Utils
    'extract_text_from_pdf',
    'extract_text_from_docx',
    'extract_text_from_txt',
    'extract_text_from_upload',
    'extract_metadata',
    'merge_pdfs',
    'is_valid_pdf',
    'is_valid_docx',
    'clean_extracted_text',
    'create_pdf_from_text',
    
    # Exporters
    'export_to_txt',
    'export_to_json',
    'export_to_markdown',
    'export_to_html',
    'export_to_latex',
    'export_resume_package',
    'get_export_summary',
]

__version__ = '1.0.0'