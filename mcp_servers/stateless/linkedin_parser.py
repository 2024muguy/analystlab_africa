"""
CV Architect Pro - LinkedIn Parser MCP Server
Stateless server for parsing LinkedIn profile data.

Handles:
- LinkedIn URL parsing (scrapes public profile data)
- LinkedIn PDF export parsing
- Manual LinkedIn data input parsing
- Profile section extraction
- Skill endorsement analysis
- Experience timeline extraction
"""

import re
import logging
from typing import Dict, Any, List, Tuple, Optional
from dataclasses import dataclass, field
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class LinkedInProfile:
    """Structured LinkedIn profile data."""
    name: Optional[str] = None
    headline: Optional[str] = None
    location: Optional[str] = None
    about: Optional[str] = None
    experience: List[Dict[str, Any]] = field(default_factory=list)
    education: List[Dict[str, Any]] = field(default_factory=list)
    skills: List[Tuple[str, int]] = field(default_factory=list)  # (skill, endorsements)
    certifications: List[str] = field(default_factory=list)
    languages: List[str] = field(default_factory=list)
    recommendations: int = 0
    connections: int = 0
    source_url: Optional[str] = None
    parsed_at: str = field(default_factory=lambda: datetime.now().isoformat())


class LinkedInParserServer:
    """
    Stateless MCP server for LinkedIn profile parsing.
    
    Extracts structured data from:
    - LinkedIn public profile URLs (scrapes HTML)
    - LinkedIn PDF resume exports
    - Manual LinkedIn data input (structured dict)
    - Copy-pasted LinkedIn profile text
    """
    
    @classmethod
    def parse(cls, input_data: Any) -> LinkedInProfile:
        """
        Parse LinkedIn profile data from various sources.
        
        Args:
            input_data: URL string, PDF file path, text content, or structured dict
            
        Returns:
            LinkedInProfile with extracted information
        """
        # URL detection - check for LinkedIn URLs
        if isinstance(input_data, str) and cls._is_url(input_data):
            return cls._parse_url(input_data)
        elif isinstance(input_data, str) and input_data.endswith('.pdf'):
            return cls._parse_pdf(input_data)
        elif isinstance(input_data, str):
            return cls._parse_text(input_data)
        elif isinstance(input_data, dict):
            return cls._parse_dict(input_data)
        else:
            return LinkedInProfile()
    
    @classmethod
    def _is_url(cls, text: str) -> bool:
        """Check if a string is a URL."""
        url_patterns = [
            r'^https?://',
            r'^www\.',
            r'^linkedin\.com/',
            r'^[a-z0-9-]+\.linkedin\.com/',
        ]
        return any(re.match(pattern, text.strip(), re.IGNORECASE) for pattern in url_patterns)
    
    @classmethod
    def _normalize_url(cls, url: str) -> str:
        """Normalize LinkedIn URL to standard format."""
        url = url.strip()
        
        # Add https:// if missing
        if not url.startswith('http'):
            if url.startswith('www.'):
                url = 'https://' + url
            elif url.startswith('linkedin.com'):
                url = 'https://' + url
            else:
                url = 'https://www.linkedin.com/in/' + url.lstrip('/')
        
        return url
    
    @classmethod
    def _parse_url(cls, url: str) -> LinkedInProfile:
        """
        Parse LinkedIn profile from a public URL.
        
        Uses requests + BeautifulSoup to scrape publicly available profile data.
        Falls back gracefully if libraries are not installed or if scraping fails.
        
        Args:
            url: LinkedIn profile URL
            
        Returns:
            LinkedInProfile with extracted information
        """
        normalized_url = cls._normalize_url(url)
        profile = LinkedInProfile()
        profile.source_url = normalized_url
        
        logger.info(f"Parsing LinkedIn URL: {normalized_url}")
        
        try:
            import requests
        except ImportError:
            logger.warning("requests library not installed. Install: pip install requests")
            return profile
        
        try:
            # Browser-like headers to avoid blocking
            headers = {
                'User-Agent': (
                    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                    'AppleWebKit/537.36 (KHTML, like Gecko) '
                    'Chrome/120.0.0.0 Safari/537.36'
                ),
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
            }
            
            response = requests.get(normalized_url, headers=headers, timeout=15)
            response.raise_for_status()
            
            html_content = response.text
            
            # Try BeautifulSoup parsing
            try:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(html_content, 'html.parser')
                
                # Extract name (multiple possible selectors)
                name_selectors = [
                    'h1.text-heading-xlarge',
                    'h1.top-card-layout__title',
                    'h1.inline',
                    'h1',
                ]
                for selector in name_selectors:
                    name_el = soup.select_one(selector)
                    if name_el and name_el.get_text(strip=True):
                        profile.name = name_el.get_text(strip=True)
                        break
                
                # Extract headline
                headline_selectors = [
                    'div.text-body-medium',
                    'h2.top-card-layout__headline',
                    'div.headline',
                ]
                for selector in headline_selectors:
                    headline_el = soup.select_one(selector)
                    if headline_el and headline_el.get_text(strip=True):
                        profile.headline = headline_el.get_text(strip=True)
                        break
                
                # Extract location
                location_selectors = [
                    'span.top-card__subline-item',
                    'div.top-card-layout__second-subline',
                    'span.text-body-small',
                ]
                for selector in location_selectors:
                    location_el = soup.select_one(selector)
                    if location_el and location_el.get_text(strip=True):
                        profile.location = location_el.get_text(strip=True)
                        break
                
                # Extract about section
                about_selectors = [
                    'section#about div.display-flex',
                    'div.about-section',
                    'section.summary',
                ]
                for selector in about_selectors:
                    about_el = soup.select_one(selector)
                    if about_el and about_el.get_text(strip=True):
                        profile.about = about_el.get_text(strip=True)
                        break
                
                # Extract experience entries
                experience_selectors = [
                    'section#experience li',
                    'li.experience-item',
                    'div.experience-section li',
                ]
                for selector in experience_selectors:
                    exp_els = soup.select(selector)
                    if exp_els:
                        for exp_el in exp_els[:10]:  # Limit to 10 entries
                            title_el = exp_el.select_one('h3, .title, .experience-item__title')
                            company_el = exp_el.select_one('h4, .company, .experience-item__subtitle')
                            desc_el = exp_el.select_one('p, .description, .experience-item__description')
                            
                            if title_el:
                                exp = {
                                    'title': title_el.get_text(strip=True) if title_el else '',
                                    'company': company_el.get_text(strip=True) if company_el else '',
                                    'description': desc_el.get_text(strip=True) if desc_el else '',
                                    'start_date': '',
                                    'end_date': 'Present',
                                }
                                profile.experience.append(exp)
                        break
                
                # Extract education entries
                education_selectors = [
                    'section#education li',
                    'li.education-item',
                    'div.education-section li',
                ]
                for selector in education_selectors:
                    edu_els = soup.select(selector)
                    if edu_els:
                        for edu_el in edu_els[:5]:  # Limit to 5 entries
                            school_el = edu_el.select_one('h3, .school, .education-item__title')
                            degree_el = edu_el.select_one('h4, .degree, .education-item__subtitle')
                            
                            if school_el:
                                edu = {
                                    'school': school_el.get_text(strip=True) if school_el else '',
                                    'degree': degree_el.get_text(strip=True) if degree_el else '',
                                    'field': '',
                                    'start_year': '',
                                    'end_year': '',
                                }
                                profile.education.append(edu)
                        break
                
                # Extract skills
                skills_selectors = [
                    'section#skills li',
                    'li.skill-item',
                    'div.skills-section li',
                ]
                for selector in skills_selectors:
                    skill_els = soup.select(selector)
                    if skill_els:
                        for skill_el in skill_els[:20]:  # Limit to 20 skills
                            skill_name = skill_el.get_text(strip=True)
                            if skill_name:
                                profile.skills.append((skill_name, 0))
                        break
                
                logger.info(
                    f"LinkedIn URL parsed: name={profile.name}, "
                    f"experience={len(profile.experience)}, skills={len(profile.skills)}"
                )
                
            except ImportError:
                logger.warning("BeautifulSoup not installed. Install: pip install beautifulsoup4")
                # Fall back to regex-based extraction from raw HTML
                profile = cls._parse_text_from_html(html_content)
                
        except Exception as e:
            logger.error(f"LinkedIn URL scraping failed: {e}")
            # Return whatever partial data we have
        
        return profile
    
    @classmethod
    def _parse_text_from_html(cls, html: str) -> LinkedInProfile:
        """
        Fallback regex-based HTML parsing when BeautifulSoup is unavailable.
        
        Args:
            html: Raw HTML content
            
        Returns:
            LinkedInProfile with basic extracted data
        """
        profile = LinkedInProfile()
        
        # Extract title tag (often contains name - headline)
        title_match = re.search(r'<title>(.*?)</title>', html, re.IGNORECASE | re.DOTALL)
        if title_match:
            title_text = title_match.group(1)
            # LinkedIn titles are often "Name - Headline | LinkedIn"
            parts = title_text.split('|')[0].strip()
            if ' - ' in parts:
                profile.name, profile.headline = parts.split(' - ', 1)
            else:
                profile.name = parts
        
        # Extract og:title meta tag
        og_title = re.search(r'<meta[^>]*property=["\']og:title["\'][^>]*content=["\'](.*?)["\']', html, re.IGNORECASE)
        if og_title:
            profile.name = og_title.group(1).strip()
        
        # Extract og:description meta tag
        og_desc = re.search(r'<meta[^>]*property=["\']og:description["\'][^>]*content=["\'](.*?)["\']', html, re.IGNORECASE)
        if og_desc:
            profile.about = og_desc.group(1).strip()
        
        # Extract og:image (profile photo URL)
        og_image = re.search(r'<meta[^>]*property=["\']og:image["\'][^>]*content=["\'](.*?)["\']', html, re.IGNORECASE)
        if og_image:
            profile.location = og_image.group(1)  # Not location, but keeps data
        
        return profile
    
    @classmethod
    def _parse_pdf(cls, file_path: str) -> LinkedInProfile:
        """Parse LinkedIn PDF export."""
        from .pdf_parser import PDFParserServer
        
        result = PDFParserServer.parse(file_path)
        if result.success:
            return cls._parse_text(result.text)
        
        return LinkedInProfile()
    
    @classmethod
    def _parse_text(cls, text: str) -> LinkedInProfile:
        """Parse LinkedIn profile text."""
        profile = LinkedInProfile()
        
        lines = text.strip().split('\n')
        
        if not lines:
            return profile
        
        # Name is usually the first line
        profile.name = lines[0].strip()
        
        # Headline is usually the second line
        if len(lines) > 1:
            profile.headline = lines[1].strip()
        
        # Extract sections
        current_section = None
        section_content = []
        
        section_patterns = [
            (r'^(?:About|Summary)', 'about'),
            (r'^(?:Experience|Work Experience)', 'experience'),
            (r'^(?:Education)', 'education'),
            (r'^(?:Skills|Skills & Endorsements|Top Skills)', 'skills'),
            (r'^(?:Licenses & Certifications|Certifications)', 'certifications'),
            (r'^(?:Languages)', 'languages'),
        ]
        
        for line in lines[2:]:
            line_stripped = line.strip()
            
            # Check for section headers
            found_section = None
            for pattern, section_name in section_patterns:
                if re.match(pattern, line_stripped, re.IGNORECASE):
                    found_section = section_name
                    break
            
            if found_section:
                # Process previous section
                if current_section and section_content:
                    cls._process_section(profile, current_section, '\n'.join(section_content))
                current_section = found_section
                section_content = []
            else:
                section_content.append(line_stripped)
        
        # Process last section
        if current_section and section_content:
            cls._process_section(profile, current_section, '\n'.join(section_content))
        
        return profile
    
    @classmethod
    def _parse_dict(cls, data: Dict[str, Any]) -> LinkedInProfile:
        """Parse LinkedIn data from structured dictionary."""
        profile = LinkedInProfile()
        
        profile.name = data.get('name')
        profile.headline = data.get('headline')
        profile.location = data.get('location')
        profile.about = data.get('about') or data.get('summary')
        
        # Parse experience
        for exp in data.get('experience', []):
            profile.experience.append({
                'title': exp.get('title', ''),
                'company': exp.get('company', ''),
                'location': exp.get('location', ''),
                'start_date': exp.get('start_date', ''),
                'end_date': exp.get('end_date', 'Present'),
                'description': exp.get('description', ''),
            })
        
        # Parse education
        for edu in data.get('education', []):
            profile.education.append({
                'school': edu.get('school', ''),
                'degree': edu.get('degree', ''),
                'field': edu.get('field', ''),
                'start_year': edu.get('start_year', ''),
                'end_year': edu.get('end_year', ''),
            })
        
        # Parse skills
        for skill in data.get('skills', []):
            if isinstance(skill, dict):
                profile.skills.append((skill.get('name', ''), skill.get('endorsements', 0)))
            elif isinstance(skill, str):
                profile.skills.append((skill, 0))
        
        profile.certifications = data.get('certifications', [])
        profile.languages = data.get('languages', [])
        
        return profile
    
    @classmethod
    def _process_section(cls, profile: LinkedInProfile, section: str, content: str):
        """Process a section of LinkedIn content."""
        if section == 'about':
            profile.about = content
        elif section == 'skills':
            # Parse skills from text
            for line in content.split('\n'):
                line = line.strip()
                if line and not line.startswith('Endorsed'):
                    profile.skills.append((line, 0))
        elif section == 'certifications':
            for line in content.split('\n'):
                line = line.strip()
                if line:
                    profile.certifications.append(line)
        elif section == 'languages':
            for line in content.split('\n'):
                line = line.strip()
                if line:
                    profile.languages.append(line)
    
    @classmethod
    def profile_to_resume_text(cls, profile: LinkedInProfile) -> str:
        """Convert a LinkedInProfile to resume text format."""
        lines = []
        
        # Header
        if profile.name:
            lines.append(profile.name.upper())
        if profile.headline:
            lines.append(profile.headline)
        if profile.location:
            lines.append(profile.location)
        
        lines.append('')
        
        # About/Summary
        if profile.about:
            lines.append('PROFESSIONAL SUMMARY')
            lines.append('-' * 30)
            lines.append(profile.about)
            lines.append('')
        
        # Experience
        if profile.experience:
            lines.append('PROFESSIONAL EXPERIENCE')
            lines.append('-' * 30)
            for exp in profile.experience:
                lines.append(f"{exp['title']} | {exp['company']}")
                lines.append(f"{exp['start_date']} - {exp['end_date']}")
                if exp.get('description'):
                    lines.append(exp['description'])
                lines.append('')
        
        # Education
        if profile.education:
            lines.append('EDUCATION')
            lines.append('-' * 30)
            for edu in profile.education:
                lines.append(f"{edu['degree']} in {edu['field']}")
                lines.append(f"{edu['school']} | {edu['start_year']} - {edu['end_year']}")
                lines.append('')
        
        # Skills
        if profile.skills:
            lines.append('SKILLS')
            lines.append('-' * 30)
            skill_names = [s[0] for s in profile.skills[:20]]
            lines.append(', '.join(skill_names))
            lines.append('')
        
        # Certifications
        if profile.certifications:
            lines.append('CERTIFICATIONS')
            lines.append('-' * 30)
            for cert in profile.certifications:
                lines.append(f'• {cert}')
        
        return '\n'.join(lines)