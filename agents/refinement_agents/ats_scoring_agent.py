"""
CV Architect Pro - ATS Scoring Agent
Refinement agent for detailed ATS compatibility scoring and recommendations.

Handles:
- Comprehensive ATS compatibility analysis
- Section-by-section scoring
- Keyword optimization recommendations
- Format compatibility checking
- Industry-specific ATS rule application
"""

import re
import json
import logging
from typing import Dict, List, Any, Tuple, Optional

from ..base_agent import BaseAgent, AgentConfig, AgentResponse

logger = logging.getLogger(__name__)


class ATSScoringAgent(BaseAgent):
    """
    Specialized agent for ATS compatibility scoring.
    
    Provides detailed analysis of how well a resume will perform
    with Applicant Tracking Systems, including specific recommendations
    for improvement.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize the ATS Scoring Agent."""
        config = AgentConfig(
            name="ATSScoringAgent",
            domain="General",
            description="Scores resumes for ATS compatibility and provides optimization recommendations",
            system_prompt="""You are an ATS (Applicant Tracking System) optimization specialist. You analyze resumes for compatibility with major ATS platforms (Workday, Taleo, Greenhouse, Lever, iCIMS) and provide actionable recommendations.

SCORING CRITERIA:
1. Keyword Optimization (30%): Match with job description keywords
2. Format Compatibility (25%): Clean, machine-readable formatting
3. Section Completeness (20%): All expected sections present
4. Contact Information (10%): Complete and properly formatted
5. File & Format (10%): Appropriate format, no images/tables
6. Experience Quantification (5%): Metrics and achievements

OUTPUT: Detailed breakdown with scores, issues, and prioritized fixes.""",
            temperature=0.3,
            max_tokens=3000,
        )
        super().__init__(config)
    
    def score_resume(
        self,
        resume_text: str,
        job_description: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Perform comprehensive ATS scoring.
        
        Args:
            resume_text: Resume content
            job_description: Optional job description for keyword matching
            
        Returns:
            Detailed ATS score breakdown
        """
        scores = {}
        issues = []
        recommendations = []
        
        # 1. Format Compatibility (25%)
        format_result = self._check_format_compatibility(resume_text)
        scores['format_compatibility'] = format_result
        issues.extend(format_result['issues'])
        recommendations.extend(format_result['recommendations'])
        
        # 2. Section Completeness (20%)
        section_result = self._check_section_completeness(resume_text)
        scores['section_completeness'] = section_result
        issues.extend(section_result['issues'])
        recommendations.extend(section_result['recommendations'])
        
        # 3. Contact Information (10%)
        contact_result = self._check_contact_information(resume_text)
        scores['contact_information'] = contact_result
        issues.extend(contact_result['issues'])
        recommendations.extend(contact_result['recommendations'])
        
        # 4. Keyword Optimization (30%) - only if job description provided
        if job_description:
            keyword_result = self._check_keyword_optimization(resume_text, job_description)
            scores['keyword_optimization'] = keyword_result
            issues.extend(keyword_result['issues'])
            recommendations.extend(keyword_result['recommendations'])
        else:
            scores['keyword_optimization'] = {
                'score': 0,
                'max_score': 30,
                'issues': [],
                'recommendations': ['Provide a job description for keyword matching analysis'],
            }
        
        # 5. Experience Quantification (5%)
        quant_result = self._check_quantification(resume_text)
        scores['quantification'] = quant_result
        issues.extend(quant_result['issues'])
        recommendations.extend(quant_result['recommendations'])
        
        # 6. File & Format (10%)
        file_result = self._check_file_format(resume_text)
        scores['file_format'] = file_result
        issues.extend(file_result['issues'])
        recommendations.extend(file_result['recommendations'])
        
        # Calculate overall score
        overall = sum(s['score'] for s in scores.values())
        max_score = sum(s.get('max_score', s['score']) for s in scores.values())
        
        return {
            'overall_score': round(overall, 1),
            'max_possible': max_score,
            'percentage': round((overall / max(max_score, 1)) * 100, 1),
            'breakdown': scores,
            'total_issues': len(issues),
            'issues': issues,
            'recommendations': recommendations[:10],
            'priority_fixes': self._prioritize_fixes(issues, recommendations),
            'ats_friendly': overall / max(max_score, 1) >= 0.7,
        }
    
    def _check_format_compatibility(self, text: str) -> Dict[str, Any]:
        """Check ATS format compatibility."""
        issues = []
        recommendations = []
        score = 25.0
        
        # Check for problematic elements
        if '\t' in text:
            score -= 2
            issues.append("Contains tab characters - replace with spaces")
            recommendations.append("Replace all tabs with spaces for ATS compatibility")
        
        # Check for images/graphics indicators
        if '[' in text and ']' in text:
            # Could be image placeholders
            pass
        
        # Check for consistent date formats
        date_formats = [
            r'\d{1,2}/\d{1,2}/\d{4}',
            r'\d{1,2}-\d{1,2}-\d{4}',
            r'[A-Z][a-z]+ \d{4}',
            r'\d{4}',
        ]
        
        found_formats = 0
        for fmt in date_formats:
            if re.search(fmt, text):
                found_formats += 1
        
        if found_formats > 2:
            score -= 1
            issues.append("Multiple date formats detected - use consistent format")
            recommendations.append("Use consistent date format throughout (e.g., 'Jan 2020 - Present')")
        
        # Check for standard section headers
        standard_headers = [
            'experience', 'education', 'skills', 'summary', 'contact',
        ]
        
        found_headers = sum(1 for h in standard_headers if h in text.lower())
        if found_headers < 3:
            score -= 3
            issues.append("Missing standard section headers")
            recommendations.append("Use standard section headers: Experience, Education, Skills")
        
        # Check for bullet points (ATS-friendly)
        bullet_count = len(re.findall(r'[•\-\*]', text))
        if bullet_count < 5:
            score -= 2
            issues.append("Few bullet points detected - use bullet points for experience")
            recommendations.append("Use bullet points (• or -) for experience descriptions")
        
        return {
            'score': max(score, 0),
            'max_score': 25,
            'issues': issues,
            'recommendations': recommendations,
        }
    
    def _check_section_completeness(self, text: str) -> Dict[str, Any]:
        """Check for required resume sections."""
        issues = []
        recommendations = []
        score = 20.0
        
        required_sections = {
            'experience': 'Work Experience section',
            'education': 'Education section',
            'skills': 'Skills or Core Competencies section',
        }
        
        recommended_sections = {
            'summary': 'Professional Summary',
            'certifications': 'Certifications section',
            'contact': 'Contact Information',
        }
        
        text_lower = text.lower()
        
        for section, label in required_sections.items():
            if section not in text_lower:
                score -= 5
                issues.append(f"Missing {label}")
                recommendations.append(f"Add a {label} with standard heading")
        
        for section, label in recommended_sections.items():
            if section not in text_lower:
                score -= 1
                recommendations.append(f"Consider adding a {label}")
        
        return {
            'score': max(score, 0),
            'max_score': 20,
            'issues': issues,
            'recommendations': recommendations,
        }
    
    def _check_contact_information(self, text: str) -> Dict[str, Any]:
        """Check for complete contact information."""
        issues = []
        recommendations = []
        score = 10.0
        
        # Email check
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        if not re.search(email_pattern, text):
            score -= 4
            issues.append("Missing email address")
            recommendations.append("Add professional email address")
        
        # Phone check
        phone_pattern = r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b|\(\d{3}\)\s*\d{3}[-.]?\d{4}'
        if not re.search(phone_pattern, text):
            score -= 3
            issues.append("Missing or unclear phone number")
            recommendations.append("Add phone number in standard format")
        
        # LinkedIn check
        linkedin_pattern = r'linkedin\.com/in/'
        if not re.search(linkedin_pattern, text, re.IGNORECASE):
            score -= 2
            recommendations.append("Consider adding LinkedIn profile URL")
        
        # Location check (city, state/country)
        location_indicators = [
            r'[A-Z][a-z]+,\s*[A-Z]{2}',  # City, ST
            r'[A-Z][a-z]+,\s*[A-Z][a-z]+',  # City, Country
        ]
        
        has_location = any(re.search(pat, text[:500]) for pat in location_indicators)
        if not has_location:
            score -= 1
            recommendations.append("Add city and state/country to your contact header")
        
        return {
            'score': max(score, 0),
            'max_score': 10,
            'issues': issues,
            'recommendations': recommendations,
        }
    
    def _check_keyword_optimization(
        self, resume: str, job_desc: str
    ) -> Dict[str, Any]:
        """Check keyword optimization against job description."""
        issues = []
        recommendations = []
        score = 30.0
        
        # Extract keywords from job description
        jd_words = set(re.findall(r'\b[a-zA-Z]{4,}\b', job_desc.lower()))
        resume_words = set(re.findall(r'\b[a-zA-Z]{4,}\b', resume.lower()))
        
        # Filter stop words
        stop_words = {
            'the', 'and', 'for', 'with', 'that', 'this', 'from', 'have',
            'been', 'were', 'they', 'will', 'would', 'could', 'should',
            'about', 'also', 'into', 'more', 'some', 'such', 'than',
        }
        
        jd_meaningful = jd_words - stop_words
        resume_meaningful = resume_words - stop_words
        
        if jd_meaningful:
            matching = jd_meaningful & resume_meaningful
            missing = jd_meaningful - resume_meaningful
            
            match_rate = len(matching) / len(jd_meaningful)
            keyword_score = match_rate * 30
            
            if match_rate < 0.5:
                score = keyword_score
                issues.append(f"Low keyword match rate: {match_rate:.0%}")
                
                top_missing = list(missing)[:10]
                recommendations.append(
                    f"Add missing keywords: {', '.join(top_missing[:5])}"
                )
            else:
                score = keyword_score
        else:
            score = 15  # Neutral if can't extract keywords
        
        return {
            'score': min(score, 30),
            'max_score': 30,
            'match_rate': round(match_rate, 2) if jd_meaningful else 0,
            'matching_keywords': len(matching) if jd_meaningful else 0,
            'missing_keywords': len(missing) if jd_meaningful else 0,
            'issues': issues,
            'recommendations': recommendations,
        }
    
    def _check_quantification(self, text: str) -> Dict[str, Any]:
        """Check for quantifiable achievements."""
        issues = []
        recommendations = []
        score = 5.0
        
        # Patterns for quantified achievements
        quant_patterns = [
            (r'\d+%', 'percentages'),
            (r'\$\d+', 'dollar amounts'),
            (r'\d+\s*(?:users|customers|clients|people|members)', 'people metrics'),
            (r'\d+\s*(?:team|department|organization)', 'team size'),
            (r'increased.*\d+', 'growth metrics'),
            (r'reduced.*\d+', 'reduction metrics'),
            (r'\d+x', 'multiplier metrics'),
            (r'\d+\s*(?:hours|days|weeks|months)', 'time metrics'),
        ]
        
        found_types = set()
        for pattern, metric_type in quant_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                found_types.add(metric_type)
        
        if len(found_types) >= 4:
            score = 5.0
        elif len(found_types) >= 2:
            score = 3.0
            recommendations.append("Add more quantifiable achievements (percentages, dollar amounts, time saved)")
        else:
            score = 1.0
            issues.append("Few quantifiable achievements detected")
            recommendations.append("Add numbers to achievements: %, $, team sizes, timeframes")
        
        return {
            'score': score,
            'max_score': 5,
            'metric_types_found': list(found_types),
            'issues': issues,
            'recommendations': recommendations,
        }
    
    def _check_file_format(self, text: str) -> Dict[str, Any]:
        """Check file format compatibility."""
        issues = []
        recommendations = []
        score = 10.0
        
        # Check length
        words = len(text.split())
        if words < 150:
            score -= 3
            issues.append(f"Resume is short ({words} words)")
            recommendations.append("Add more detail - aim for 250-750 words")
        elif words > 1500:
            score -= 2
            issues.append(f"Resume is very long ({words} words)")
            recommendations.append("Condense to 1-2 pages (500-750 words optimal)")
        
        # Check for special characters that confuse ATS
        problematic_chars = ['|', '~', '^', '`', '\\']
        found_problematic = [c for c in problematic_chars if c in text]
        if found_problematic:
            score -= 2
            issues.append(f"Contains characters that may confuse ATS: {', '.join(found_problematic)}")
            recommendations.append("Remove special characters that ATS may not parse correctly")
        
        # Check for consistent font indicators (bold, italic markers)
        if '**' in text or '__' in text:
            score -= 1
            recommendations.append("Remove markdown formatting - ATS reads plain text")
        
        return {
            'score': max(score, 0),
            'max_score': 10,
            'issues': issues,
            'recommendations': recommendations,
        }
    
    def _prioritize_fixes(
        self, issues: List[str], recommendations: List[str]
    ) -> List[Dict[str, Any]]:
        """Prioritize fixes by impact."""
        priority_fixes = []
        
        # Critical: Missing sections, contact info
        critical_patterns = ['missing', 'no email', 'no phone']
        for rec in recommendations:
            if any(p in rec.lower() for p in critical_patterns):
                priority_fixes.append({
                    'priority': 'Critical',
                    'action': rec,
                    'impact': 'High - Required for ATS to process your application',
                })
        
        # Important: Keywords, formatting
        important_patterns = ['keyword', 'bullet', 'format', 'quantif']
        for rec in recommendations:
            if any(p in rec.lower() for p in important_patterns):
                if rec not in [p['action'] for p in priority_fixes]:
                    priority_fixes.append({
                        'priority': 'Important',
                        'action': rec,
                        'impact': 'Medium - Significantly improves ATS ranking',
                    })
        
        # Nice-to-have: Everything else
        for rec in recommendations:
            if rec not in [p['action'] for p in priority_fixes]:
                priority_fixes.append({
                    'priority': 'Nice-to-have',
                    'action': rec,
                    'impact': 'Low - Enhances overall presentation',
                })
        
        return priority_fixes[:8]
    
    def process_resume(
        self,
        resume_text: str,
        job_description: Optional[str] = None,
        additional_context: Optional[Dict] = None
    ) -> AgentResponse:
        """Process a resume for ATS scoring."""
        result = self.score_resume(resume_text, job_description)
        
        lines = [
            "## ATS COMPATIBILITY SCORE",
            f"**Overall Score: {result['percentage']}%** ({result['overall_score']}/{result['max_possible']})",
            f"**ATS Friendly: {'✅ Yes' if result['ats_friendly'] else '❌ Needs Improvement'}**",
            "",
            "### Score Breakdown:",
        ]
        
        for category, details in result['breakdown'].items():
            category_name = category.replace('_', ' ').title()
            cat_score = details['score']
            cat_max = details.get('max_score', cat_score)
            pct = (cat_score / cat_max * 100) if cat_max > 0 else 0
            
            if pct >= 80:
                emoji = '✅'
            elif pct >= 50:
                emoji = '⚠️'
            else:
                emoji = '❌'
            
            lines.append(f"- {emoji} **{category_name}**: {cat_score}/{cat_max} ({pct:.0f}%)")
        
        lines.extend([
            "",
            f"### Issues Found: {result['total_issues']}",
        ])
        
        for issue in result['issues'][:5]:
            lines.append(f"- ⚠️ {issue}")
        
        lines.extend([
            "",
            "### Priority Fixes:",
        ])
        
        for fix in result['priority_fixes'][:5]:
            priority_emoji = {'Critical': '🔴', 'Important': '🟡', 'Nice-to-have': '🟢'}
            emoji = priority_emoji.get(fix['priority'], '⚪')
            lines.append(f"- {emoji} [{fix['priority']}] {fix['action']}")
            lines.append(f"  *{fix['impact']}*")
        
        return AgentResponse(
            content='\n'.join(lines),
            agent_name=self.name,
            confidence_score=0.90,
            tokens_used=len('\n'.join(lines).split()),
            processing_time=0.0,
            metadata={'ats_result': result},
        )