"""
CV Architect Pro - Keyword Extraction MCP Server
Stateless server for extracting key skills and requirements from job descriptions.

Provides:
- Skill extraction with confidence scores
- Certification and qualification detection
- Experience level identification
- Education requirement parsing
- Soft skill identification
- Industry-specific terminology extraction
"""

import re
import logging
from typing import Dict, Any, List, Tuple, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class ExtractedKeywords:
    """Structured keyword extraction result."""
    technical_skills: List[Tuple[str, float]]
    soft_skills: List[Tuple[str, float]]
    certifications: List[str]
    qualifications: List[str]
    experience_requirements: Dict[str, Any]
    education_requirements: Dict[str, Any]
    industry_terms: List[str]
    total_keywords: int
    extracted_at: str = field(default_factory=lambda: datetime.now().isoformat())


class KeywordExtractionServer:
    """
    Stateless MCP server for keyword extraction from job descriptions.
    
    Extracts structured information including:
    - Technical skills with confidence scores
    - Soft skills and interpersonal qualities
    - Required certifications and licenses
    - Experience level and years required
    - Education and degree requirements
    - Industry-specific terminology
    """
    
    # Comprehensive skills database
    TECHNICAL_SKILLS = {
        # Programming Languages
        'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'ruby', 'go',
        'rust', 'swift', 'kotlin', 'scala', 'r', 'matlab', 'perl', 'php',
        'dart', 'elixir', 'haskell', 'clojure', 'lua', 'groovy', 'objective-c',
        
        # Web Development
        'react', 'angular', 'vue.js', 'next.js', 'node.js', 'django', 'flask',
        'spring boot', 'express.js', 'ruby on rails', 'laravel', 'asp.net',
        'html', 'css', 'sass', 'less', 'bootstrap', 'tailwind css', 'jquery',
        'graphql', 'rest api', 'soap', 'webpack', 'babel', 'npm', 'yarn',
        
        # Cloud & DevOps
        'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'jenkins',
        'github actions', 'gitlab ci', 'circleci', 'ansible', 'puppet', 'chef',
        'prometheus', 'grafana', 'elk stack', 'splunk', 'datadog', 'new relic',
        
        # Data & Analytics
        'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch',
        'cassandra', 'dynamodb', 'snowflake', 'bigquery', 'redshift',
        'tableau', 'power bi', 'looker', 'excel', 'google analytics',
        'pandas', 'numpy', 'scipy', 'scikit-learn', 'tensorflow', 'pytorch',
        'spark', 'hadoop', 'kafka', 'airflow', 'dbt',
        
        # Cybersecurity
        'security', 'penetration testing', 'vulnerability assessment',
        'firewall', 'ids/ips', 'siem', 'soc', 'incident response',
        'encryption', 'authentication', 'authorization', 'oauth', 'saml',
        
        # Design
        'figma', 'sketch', 'adobe xd', 'photoshop', 'illustrator',
        'indesign', 'after effects', 'premiere pro', 'blender', 'autocad',
        
        # Project Management
        'jira', 'confluence', 'asana', 'trello', 'monday.com', 'notion',
        'microsoft project', 'basecamp', 'slack', 'teams', 'zoom',
        
        # Business
        'salesforce', 'hubspot', 'sap', 'oracle', 'microsoft dynamics',
        'netsuite', 'workday', 'peoplesoft', 'quickbooks', 'xero',
    }
    
    SOFT_SKILLS = {
        'leadership', 'communication', 'teamwork', 'problem solving',
        'critical thinking', 'time management', 'adaptability', 'creativity',
        'collaboration', 'mentoring', 'negotiation', 'presentation',
        'conflict resolution', 'emotional intelligence', 'decision making',
        'strategic thinking', 'analytical skills', 'attention to detail',
        'project management', 'stakeholder management', 'customer service',
        'interpersonal skills', 'written communication', 'verbal communication',
        'organization', 'multitasking', 'initiative', 'self-motivation',
        'resilience', 'flexibility', 'coaching', 'facilitation',
    }
    
    CERTIFICATIONS = {
        'pmp', 'cpa', 'cfa', 'six sigma', 'scrum master', 'csm', 'cspo',
        'itil', 'aws certified', 'azure certified', 'gcp certified',
        'cisco certified', 'ccna', 'ccnp', 'ccie', 'comptia', 'a+', 'network+',
        'security+', 'ceh', 'cissp', 'cism', 'cisa', 'crisc',
        'salesforce certified', 'oracle certified', 'sap certified',
        'google certified', 'microsoft certified', 'mcse', 'mcsa',
        'prince2', 'lean', 'kaizen', 'safe', 'less',
        'bar admission', 'cpa license', 'medical license', 'board certified',
        'series 7', 'series 63', 'finra', 'cfp', 'cma', 'cpa',
    }
    
    @classmethod
    def extract(cls, text: str) -> ExtractedKeywords:
        """
        Extract all keywords from job description text.
        
        Args:
            text: Job description text
            
        Returns:
            ExtractedKeywords with categorized findings
        """
        text_lower = text.lower()
        
        # Extract technical skills
        technical_skills = cls._extract_technical_skills(text_lower)
        
        # Extract soft skills
        soft_skills = cls._extract_soft_skills(text_lower)
        
        # Extract certifications
        certifications = cls._extract_certifications(text_lower)
        
        # Extract qualifications
        qualifications = cls._extract_qualifications(text)
        
        # Extract experience requirements
        experience = cls._extract_experience_requirements(text)
        
        # Extract education requirements
        education = cls._extract_education_requirements(text)
        
        # Extract industry terms
        industry_terms = cls._extract_industry_terms(text)
        
        return ExtractedKeywords(
            technical_skills=technical_skills,
            soft_skills=soft_skills,
            certifications=certifications,
            qualifications=qualifications,
            experience_requirements=experience,
            education_requirements=education,
            industry_terms=industry_terms,
            total_keywords=(
                len(technical_skills) + len(soft_skills) + 
                len(certifications) + len(qualifications) +
                len(industry_terms)
            ),
        )
    
    @classmethod
    def _extract_technical_skills(cls, text_lower: str) -> List[Tuple[str, float]]:
        """Extract technical skills with confidence scores."""
        found_skills = []
        
        for skill in cls.TECHNICAL_SKILLS:
            if skill in text_lower:
                # Calculate confidence based on context
                confidence = 0.6
                
                # Higher confidence if in requirements section
                if any(req in text_lower[:text_lower.find(skill)] 
                      for req in ['requirements', 'qualifications', 'skills', 'must have']):
                    confidence += 0.2
                
                # Higher confidence if mentioned multiple times
                count = text_lower.count(skill)
                if count > 1:
                    confidence += min(count * 0.05, 0.15)
                
                found_skills.append((skill.title(), min(confidence, 1.0)))
        
        return sorted(found_skills, key=lambda x: x[1], reverse=True)[:30]
    
    @classmethod
    def _extract_soft_skills(cls, text_lower: str) -> List[Tuple[str, float]]:
        """Extract soft skills."""
        found_skills = []
        
        for skill in cls.SOFT_SKILLS:
            if skill in text_lower:
                found_skills.append((skill.title(), 0.7))
        
        return sorted(found_skills, key=lambda x: x[1], reverse=True)[:15]
    
    @classmethod
    def _extract_certifications(cls, text_lower: str) -> List[str]:
        """Extract required certifications."""
        found = []
        
        for cert in cls.CERTIFICATIONS:
            if cert in text_lower:
                found.append(cert.upper() if len(cert) <= 4 else cert.title())
        
        return found[:10]
    
    @classmethod
    def _extract_qualifications(cls, text: str) -> List[str]:
        """Extract qualification requirements from bullet points."""
        qualifications = []
        
        # Find bullet points with requirements
        bullet_pattern = r'[•\-\*\d+\.]\s*(.*?)(?=\n[•\-\*\d+\.]|\n\n|$)'
        matches = re.findall(bullet_pattern, text, re.DOTALL)
        
        for match in matches[:15]:
            clean = match.strip()
            if len(clean) > 10 and len(clean) < 200:
                qualifications.append(clean)
        
        return qualifications
    
    @classmethod
    def _extract_experience_requirements(cls, text: str) -> Dict[str, Any]:
        """Extract experience level requirements."""
        experience = {
            'years_required': None,
            'level': None,
            'specific_experience': [],
        }
        
        # Find years of experience
        years_patterns = [
            r'(\d+)[\+]?\s*(?:years|yrs)(?:\s*(?:of|in)\s*experience)?',
            r'(?:minimum|at least|over|more than)\s*(\d+)\s*(?:years|yrs)',
            r'(\d+)\s*\+\s*(?:years|yrs)',
        ]
        
        for pattern in years_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                experience['years_required'] = int(match.group(1))
                break
        
        # Determine level
        text_lower = text.lower()
        if any(t in text_lower for t in ['senior', 'lead', 'principal', 'staff', 'architect']):
            experience['level'] = 'Senior'
        elif any(t in text_lower for t in ['mid-level', 'mid level', 'intermediate']):
            experience['level'] = 'Mid-Level'
        elif any(t in text_lower for t in ['junior', 'entry-level', 'entry level', 'associate', 'graduate']):
            experience['level'] = 'Junior/Entry'
        
        return experience
    
    @classmethod
    def _extract_education_requirements(cls, text: str) -> Dict[str, Any]:
        """Extract education requirements."""
        education = {
            'degree_level': None,
            'fields': [],
            'specific_requirements': [],
        }
        
        text_lower = text.lower()
        
        # Degree level detection
        if any(d in text_lower for d in ['phd', 'doctorate', 'doctoral']):
            education['degree_level'] = 'Doctorate'
        elif any(d in text_lower for d in ['master', 'msc', 'ma', 'mba', 'm.s.', 'm.a.']):
            education['degree_level'] = 'Masters'
        elif any(d in text_lower for d in ['bachelor', 'bs', 'ba', 'b.s.', 'b.a.', 'undergraduate']):
            education['degree_level'] = 'Bachelors'
        elif any(d in text_lower for d in ['associate', 'a.a.', 'a.s.']):
            education['degree_level'] = 'Associate'
        
        # Common fields of study
        fields = [
            'computer science', 'engineering', 'business', 'marketing',
            'finance', 'accounting', 'mathematics', 'statistics',
            'physics', 'chemistry', 'biology', 'psychology',
            'communications', 'journalism', 'design', 'art',
            'nursing', 'medicine', 'law', 'education',
        ]
        
        for field in fields:
            if field in text_lower:
                education['fields'].append(field.title())
        
        return education
    
    @classmethod
    def _extract_industry_terms(cls, text: str) -> List[str]:
        """Extract industry-specific terminology."""
        industry_terms = set()
        
        # Financial terms
        financial_terms = ['roi', 'p&l', 'ebitda', 'revenue', 'forecast', 'budget']
        for term in financial_terms:
            if term in text.lower():
                industry_terms.add(term.upper())
        
        # Tech terms
        tech_terms = ['agile', 'scrum', 'kanban', 'sprint', 'devops', 'ci/cd']
        for term in tech_terms:
            if term in text.lower():
                industry_terms.add(term.title())
        
        # Medical terms
        medical_terms = ['patient', 'clinical', 'hipaa', 'diagnosis', 'treatment']
        for term in medical_terms:
            if term in text.lower():
                industry_terms.add(term.title())
        
        return sorted(list(industry_terms))
    
    @classmethod
    def get_keyword_summary(cls, extracted: ExtractedKeywords) -> Dict[str, Any]:
        """Get a summary of extracted keywords."""
        return {
            'total_keywords': extracted.total_keywords,
            'top_technical_skills': [s[0] for s in extracted.technical_skills[:10]],
            'top_soft_skills': [s[0] for s in extracted.soft_skills[:5]],
            'required_certifications': extracted.certifications,
            'years_of_experience': extracted.experience_requirements.get('years_required'),
            'experience_level': extracted.experience_requirements.get('level'),
            'degree_required': extracted.education_requirements.get('degree_level'),
            'recommended_fields': extracted.education_requirements.get('fields', [])[:5],
        }