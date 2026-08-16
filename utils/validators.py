"""
CV Architect Pro - Input Validators
Functions for validating user inputs, resume content, and job descriptions.
"""

import re
import os
from typing import Tuple, Optional, List


def validate_email(email: str) -> Tuple[bool, str]:
    """
    Validate email address format.
    
    Args:
        email: Email address to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not email:
        return False, "Email address is required."
    
    if not isinstance(email, str):
        return False, "Email must be a string."
    
    email = email.strip()
    
    # Length check
    if len(email) > 254:
        return False, "Email address is too long (max 254 characters)."
    
    # Pattern check
    pattern = r'^[a-zA-Z0-9][a-zA-Z0-9._%+-]*@[a-zA-Z0-9][a-zA-Z0-9.-]*\.[a-zA-Z]{2,}$'
    
    if not re.match(pattern, email):
        return False, "Invalid email format. Expected: user@domain.com"
    
    # Check for common typos
    common_typos = ['gmail.con', 'yahoo.con', 'hotmail.con', '.comm']
    for typo in common_typos:
        if typo in email.lower():
            suggestion = email.lower().replace(typo, typo.replace('con', 'com').replace('comm', 'com'))
            return False, f"Did you mean '{suggestion}'?"
    
    return True, ""


def validate_phone(phone: str) -> Tuple[bool, str]:
    """
    Validate phone number format.
    
    Args:
        phone: Phone number to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not phone:
        return False, "Phone number is required."
    
    phone = phone.strip()
    
    # Remove common separators
    cleaned = re.sub(r'[\s\-\(\)\.\+]', '', phone)
    
    # Check if only digits remain
    if not cleaned.isdigit():
        return False, "Phone number should contain only digits, spaces, hyphens, parentheses, or plus sign."
    
    # Length check (7-15 digits for international numbers)
    if len(cleaned) < 7:
        return False, "Phone number is too short (minimum 7 digits)."
    
    if len(cleaned) > 15:
        return False, "Phone number is too long (maximum 15 digits)."
    
    return True, ""


def validate_url(url: str) -> Tuple[bool, str]:
    """
    Validate URL format.
    
    Args:
        url: URL to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not url:
        return False, "URL is required."
    
    url = url.strip()
    
    pattern = r'^https?://[^\s/$.?#].[^\s]*$'
    
    if not re.match(pattern, url):
        return False, "Invalid URL format. Expected: https://example.com"
    
    # Check length
    if len(url) > 2048:
        return False, "URL is too long (max 2048 characters)."
    
    return True, ""


def validate_resume_length(text: str, min_words: int = 50, max_words: int = 5000) -> Tuple[bool, str]:
    """
    Validate resume text length.
    
    Args:
        text: Resume text
        min_words: Minimum word count
        max_words: Maximum word count
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not text:
        return False, "Resume text is required."
    
    if not isinstance(text, str):
        return False, "Resume must be text."
    
    word_count = len(text.split())
    
    if word_count < min_words:
        return False, f"Resume is too short. Found {word_count} words, minimum is {min_words}."
    
    if word_count > max_words:
        return False, f"Resume is too long. Found {word_count} words, maximum is {max_words}."
    
    return True, ""


def validate_job_description(text: str, min_words: int = 30, max_words: int = 10000) -> Tuple[bool, str]:
    """
    Validate job description text length.
    
    Args:
        text: Job description text
        min_words: Minimum word count
        max_words: Maximum word count
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not text:
        return False, "Job description is required."
    
    word_count = len(text.split())
    
    if word_count < min_words:
        return False, f"Job description is too short. Found {word_count} words, minimum is {min_words}."
    
    if word_count > max_words:
        return False, f"Job description is too long. Found {word_count} words, maximum is {max_words}."
    
    # Check for job-related keywords to ensure it's actually a job description
    job_keywords = [
        'responsibilities', 'qualifications', 'requirements', 'experience',
        'skills', 'education', 'salary', 'benefits', 'position', 'role',
        'candidate', 'applicant', 'hiring', 'team', 'company', 'looking for',
        'we are seeking', 'the ideal candidate', 'job description', 'duties'
    ]
    
    text_lower = text.lower()
    keyword_matches = sum(1 for kw in job_keywords if kw in text_lower)
    
    if keyword_matches < 2:
        return False, "This doesn't appear to be a valid job description. Please include job responsibilities, requirements, and qualifications."
    
    return True, ""


def sanitize_input(text: str, max_length: int = 50000) -> str:
    """
    Sanitize user input to prevent injection attacks and clean the text.
    
    Args:
        text: Input text to sanitize
        max_length: Maximum allowed length
        
    Returns:
        Sanitized text
    """
    if not text:
        return ""
    
    # Truncate if too long
    if len(text) > max_length:
        text = text[:max_length]
    
    # Remove null bytes
    text = text.replace('\x00', '')
    
    # Normalize Unicode
    try:
        import unicodedata
        text = unicodedata.normalize('NFKC', text)
    except ImportError:
        pass
    
    # Remove control characters except newlines and tabs
    text = ''.join(char for char in text if char == '\n' or char == '\t' or ord(char) >= 32)
    
    # Normalize whitespace
    text = re.sub(r'\n{4,}', '\n\n\n', text)
    text = re.sub(r' {3,}', '  ', text)
    
    return text.strip()


def validate_file_upload(filename: str, max_size_mb: int = 10) -> Tuple[bool, str]:
    """
    Validate uploaded file.
    
    Args:
        filename: Name of the uploaded file
        max_size_mb: Maximum file size in MB
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not filename:
        return False, "No file selected."
    
    # Check file extension
    allowed_extensions = {'.pdf', '.docx', '.txt', '.doc', '.rtf'}
    ext = os.path.splitext(filename)[1].lower()
    
    if ext not in allowed_extensions:
        return False, f"Unsupported file type '{ext}'. Allowed: {', '.join(allowed_extensions)}"
    
    # Check file size
    if os.path.exists(filename):
        size_mb = os.path.getsize(filename) / (1024 * 1024)
        if size_mb > max_size_mb:
            return False, f"File too large ({size_mb:.1f}MB). Maximum: {max_size_mb}MB"
    
    return True, ""


def validate_api_key(api_key: str, provider: str = "gemini") -> Tuple[bool, str]:
    """
    Validate API key format for different providers.
    
    Args:
        api_key: API key to validate
        provider: LLM provider name
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not api_key:
        return False, "API key is required."
    
    if provider.lower() == "gemini":
        # Google API keys typically start with "AI" and are 39 characters
        if not api_key.startswith("AI"):
            return False, "Invalid Gemini API key. Keys typically start with 'AI'."
        if len(api_key) < 30:
            return False, "API key appears too short. Please check your key."
    
    elif provider.lower() == "openai":
        # OpenAI keys start with "sk-"
        if not api_key.startswith("sk-"):
            return False, "Invalid OpenAI API key. Keys should start with 'sk-'."
        if len(api_key) < 40:
            return False, "API key appears too short. Please check your key."
    
    elif provider.lower() == "anthropic":
        # Anthropic keys start with "sk-ant-"
        if not api_key.startswith("sk-ant-"):
            return False, "Invalid Anthropic API key. Keys should start with 'sk-ant-'."
    
    return True, ""


def validate_domain_selection(domain: str) -> Tuple[bool, str]:
    """
    Validate domain selection.
    
    Args:
        domain: Selected domain
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    valid_domains = [
        'Auto-Detect', 'Medical', 'Legal', 'Engineering',
        'Business', 'PR', 'Academic', 'General'
    ]
    
    if domain not in valid_domains:
        return False, f"Invalid domain '{domain}'. Valid options: {', '.join(valid_domains)}"
    
    return True, ""


def validate_template_selection(template: str) -> Tuple[bool, str]:
    """
    Validate CV template selection.
    
    Args:
        template: Selected template name
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    valid_templates = ['basic', 'optimal', 'premium', 'academic', 'creative']
    
    if template not in valid_templates:
        return False, f"Invalid template '{template}'. Valid options: {', '.join(valid_templates)}"
    
    return True, ""


def validate_language_selection(language: str) -> Tuple[bool, str]:
    """
    Validate language selection.
    
    Args:
        language: Selected language
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    supported_languages = [
        'English', 'French', 'Spanish', 'German', 
        'Arabic', 'Chinese', 'Swahili'
    ]
    
    if language not in supported_languages:
        return False, f"Unsupported language '{language}'. Supported: {', '.join(supported_languages)}"
    
    return True, ""