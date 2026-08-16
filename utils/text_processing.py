"""
CV Architect Pro - Text Processing Utilities
Functions for cleaning, extracting, and processing resume text.
"""

import re
import string
from typing import List, Dict, Optional, Set, Tuple
from collections import Counter


# Common skills database for extraction
COMMON_SKILLS = {
    # Technical
    'python', 'java', 'javascript', 'typescript', 'c++', 'ruby', 'go', 'rust',
    'react', 'angular', 'vue', 'node.js', 'django', 'flask', 'spring',
    'sql', 'mongodb', 'postgresql', 'mysql', 'redis', 'elasticsearch',
    'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'jenkins',
    'git', 'linux', 'unix', 'bash', 'powershell',
    'machine learning', 'deep learning', 'nlp', 'computer vision', 'data science',
    'tensorflow', 'pytorch', 'scikit-learn', 'pandas', 'numpy',
    'rest api', 'graphql', 'microservices', 'api design',
    
    # Business
    'project management', 'agile', 'scrum', 'kanban', 'jira',
    'strategic planning', 'business development', 'stakeholder management',
    'financial analysis', 'budgeting', 'forecasting', 'p&l management',
    'marketing strategy', 'digital marketing', 'seo', 'sem', 'content marketing',
    'sales', 'negotiation', 'account management', 'crm',
    
    # Healthcare
    'patient care', 'clinical research', 'hipaa', 'emr', 'ehr',
    'diagnosis', 'treatment planning', 'medical terminology',
    'surgical procedures', 'patient education', 'healthcare management',
    
    # Legal
    'contract law', 'litigation', 'corporate law', 'intellectual property',
    'due diligence', 'compliance', 'regulatory affairs', 'legal research',
    'westlaw', 'lexisnexis', 'case management',
    
    # Soft Skills
    'leadership', 'team management', 'communication', 'problem solving',
    'critical thinking', 'time management', 'collaboration', 'mentoring',
    'public speaking', 'presentation skills', 'conflict resolution',
    
    # Certifications
    'pmp', 'cpa', 'cfa', 'six sigma', 'itil', 'aws certified',
    'cisco certified', 'comptia', 'ceh', 'cissp',
}

# Section headers commonly found in resumes
SECTION_HEADERS = [
    'summary', 'professional summary', 'objective', 'career objective',
    'experience', 'work experience', 'professional experience', 'employment',
    'education', 'academic background', 'qualifications',
    'skills', 'technical skills', 'core competencies', 'expertise',
    'certifications', 'licenses', 'credentials',
    'projects', 'portfolio', 'publications',
    'awards', 'honors', 'achievements',
    'languages', 'volunteer', 'interests', 'references',
]


def clean_text(text: str) -> str:
    """
    Clean and normalize text.
    
    Args:
        text: Input text to clean
        
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    # Normalize whitespace
    text = normalize_whitespace(text)
    
    # Remove excessive newlines
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    # Normalize bullet points
    text = re.sub(r'[•●○▪▸►▻]', '•', text)
    
    # Remove non-printable characters
    text = ''.join(char for char in text if char in string.printable)
    
    return text.strip()


def normalize_whitespace(text: str) -> str:
    """
    Normalize whitespace in text.
    
    Args:
        text: Input text
        
    Returns:
        Text with normalized whitespace
    """
    if not text:
        return ""
    
    # Replace tabs with spaces
    text = text.replace('\t', '    ')
    
    # Normalize line endings
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    
    # Remove trailing whitespace from each line
    lines = [line.rstrip() for line in text.split('\n')]
    
    return '\n'.join(lines)


def remove_special_characters(text: str, keep_punctuation: bool = True) -> str:
    """
    Remove special characters from text.
    
    Args:
        text: Input text
        keep_punctuation: Whether to keep basic punctuation
        
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    if keep_punctuation:
        # Keep letters, numbers, basic punctuation, and whitespace
        pattern = r'[^a-zA-Z0-9\s\.\,\!\?\;\:\-\(\)\[\]\'\"\@\#\$\%\&\*\+\=]'
    else:
        # Keep only letters, numbers, and whitespace
        pattern = r'[^a-zA-Z0-9\s]'
    
    return re.sub(pattern, '', text)


def extract_sections(text: str) -> Dict[str, str]:
    """
    Extract sections from resume text based on common headers.
    
    Args:
        text: Resume text
        
    Returns:
        Dictionary mapping section names to their content
    """
    sections = {}
    lines = text.split('\n')
    
    current_section = 'header'
    current_content = []
    
    for line in lines:
        line_lower = line.strip().lower().rstrip(':')
        
        # Check if line is a section header
        is_header = False
        for header in SECTION_HEADERS:
            if line_lower == header or line_lower.startswith(header):
                # Save previous section
                if current_content:
                    sections[current_section] = '\n'.join(current_content).strip()
                current_section = header
                current_content = []
                is_header = True
                break
        
        if not is_header:
            current_content.append(line)
    
    # Save last section
    if current_content:
        sections[current_section] = '\n'.join(current_content).strip()
    
    return sections


def extract_skills(text: str) -> List[Tuple[str, float]]:
    """
    Extract skills from text with confidence scores.
    
    Args:
        text: Resume or job description text
        
    Returns:
        List of (skill, confidence) tuples sorted by confidence
    """
    text_lower = text.lower()
    found_skills = []
    
    for skill in COMMON_SKILLS:
        if skill in text_lower:
            # Calculate confidence based on context
            confidence = 0.7  # Base confidence
            
            # Higher confidence if skill appears multiple times
            count = text_lower.count(skill)
            if count > 1:
                confidence += min(count * 0.1, 0.2)
            
            # Higher confidence if in skills section
            if 'skills' in text_lower[:text_lower.find(skill)]:
                confidence += 0.1
            
            found_skills.append((skill.title(), min(confidence, 1.0)))
    
    return sorted(found_skills, key=lambda x: x[1], reverse=True)


def extract_email(text: str) -> Optional[str]:
    """
    Extract email address from text.
    
    Args:
        text: Input text
        
    Returns:
        Email address if found, None otherwise
    """
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    match = re.search(email_pattern, text)
    return match.group(0) if match else None


def extract_phone(text: str) -> Optional[str]:
    """
    Extract phone number from text.
    
    Args:
        text: Input text
        
    Returns:
        Phone number if found, None otherwise
    """
    # Common phone patterns
    patterns = [
        r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',  # 123-456-7890
        r'\b\(\d{3}\)\s*\d{3}[-.]?\d{4}\b',  # (123) 456-7890
        r'\b\+\d{1,3}[-.]?\d{3}[-.]?\d{3}[-.]?\d{4}\b',  # +1-123-456-7890
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(0)
    
    return None


def extract_linkedin(text: str) -> Optional[str]:
    """
    Extract LinkedIn URL from text.
    
    Args:
        text: Input text
        
    Returns:
        LinkedIn URL if found, None otherwise
    """
    linkedin_pattern = r'linkedin\.com/in/[A-Za-z0-9\-_]+'
    match = re.search(linkedin_pattern, text, re.IGNORECASE)
    return f"https://www.{match.group(0)}" if match else None


def count_words(text: str) -> int:
    """
    Count words in text.
    
    Args:
        text: Input text
        
    Returns:
        Word count
    """
    if not text:
        return 0
    return len(text.split())


def estimate_reading_time(text: str, words_per_minute: int = 200) -> float:
    """
    Estimate reading time in minutes.
    
    Args:
        text: Input text
        words_per_minute: Reading speed (default 200 wpm for technical content)
        
    Returns:
        Estimated reading time in minutes
    """
    word_count = count_words(text)
    return round(word_count / words_per_minute, 1)


def get_most_common_words(text: str, n: int = 20, exclude_stopwords: bool = True) -> List[Tuple[str, int]]:
    """
    Get most common words in text.
    
    Args:
        text: Input text
        n: Number of top words to return
        exclude_stopwords: Whether to exclude common stop words
        
    Returns:
        List of (word, count) tuples
    """
    # Common stop words
    stopwords = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'from', 'is', 'are', 'was', 'were', 'be', 'been',
        'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
        'shall', 'should', 'may', 'might', 'must', 'can', 'could', 'i', 'me',
        'my', 'we', 'our', 'you', 'your', 'he', 'she', 'it', 'they', 'them',
        'this', 'that', 'these', 'those', 'am', 'no', 'not', 'so', 'very',
        'just', 'about', 'also', 'as', 'up', 'out', 'if', 'then', 'than',
    }
    
    words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
    
    if exclude_stopwords:
        words = [w for w in words if w not in stopwords]
    
    return Counter(words).most_common(n)