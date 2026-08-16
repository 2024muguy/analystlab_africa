"""
CV Architect Pro - Keyword Optimization Agent
Refinement agent for optimizing resume keywords against job descriptions.

Handles:
- Keyword extraction and matching
- Missing keyword identification
- Keyword density analysis
- Natural keyword integration suggestions
- Industry-specific keyword prioritization
"""

import re
import logging
from typing import Dict, List, Any, Tuple, Optional, Set
from collections import Counter

from ..base_agent import BaseAgent, AgentConfig, AgentResponse

logger = logging.getLogger(__name__)


class KeywordOptimizationAgent(BaseAgent):
    """
    Specialized agent for keyword optimization in resumes.
    
    Analyzes resumes against job descriptions and provides:
    - Missing keyword identification
    - Keyword placement recommendations
    - Density optimization suggestions
    - Industry-specific keyword prioritization
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize the Keyword Optimization Agent."""
        config = AgentConfig(
            name="KeywordOptimizationAgent",
            domain="General",
            description="Optimizes resume keywords for ATS compatibility and job matching",
            system_prompt="""You are a keyword optimization specialist for resumes. Your role is to analyze resumes against job descriptions and identify keyword gaps, suggest natural keyword integration, and optimize keyword density for ATS compatibility.

OPTIMIZATION RULES:
1. Identify missing keywords from job description
2. Suggest natural placement within existing bullet points
3. Avoid keyword stuffing - maintain readability
4. Prioritize hard skills over soft skills
5. Include variations of key terms (e.g., "managed" and "management")
6. Place most important keywords in the top third of the resume
7. Use exact match for technical terms and certifications

OUTPUT FORMAT:
For each suggestion, provide:
- The keyword to add
- Where to place it (section and context)
- How to integrate it naturally
- Priority level (Critical, Important, Nice-to-have)""",
            temperature=0.4,
            max_tokens=3000,
            domain_keywords=[
                'keyword optimization', 'ATS', 'applicant tracking system',
                'keyword density', 'keyword matching', 'job description',
                'skills matching', 'Boolean search', 'keyword stuffing',
            ],
        )
        super().__init__(config)
    
    def analyze_keyword_gaps(
        self,
        resume_text: str,
        job_description: str,
        industry: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Analyze keyword gaps between resume and job description.
        
        Args:
            resume_text: The resume content
            job_description: The target job description
            industry: Optional industry for keyword prioritization
            
        Returns:
            Dictionary with keyword analysis results
        """
        # Extract keywords from both texts
        resume_keywords = self._extract_keywords(resume_text)
        jd_keywords = self._extract_keywords(job_description)
        
        # Find matches and gaps
        matched = []
        missing = []
        
        for keyword, count in jd_keywords:
            if keyword in resume_keywords:
                matched.append({
                    'keyword': keyword,
                    'jd_frequency': count,
                    'resume_frequency': resume_keywords.get(keyword, 0),
                })
            else:
                missing.append({
                    'keyword': keyword,
                    'jd_frequency': count,
                    'priority': self._determine_priority(keyword, count, jd_keywords),
                })
        
        # Calculate match score
        total_jd_keywords = len(jd_keywords)
        match_score = (len(matched) / total_jd_keywords * 100) if total_jd_keywords > 0 else 0
        
        # Generate integration suggestions for top missing keywords
        suggestions = self._generate_integration_suggestions(
            missing[:15], resume_text, job_description
        )
        
        return {
            'match_score': round(match_score, 1),
            'total_jd_keywords': total_jd_keywords,
            'matched_keywords': matched,
            'matched_count': len(matched),
            'missing_keywords': missing,
            'missing_count': len(missing),
            'integration_suggestions': suggestions,
            'keyword_density': self._calculate_density(resume_text),
        }
    
    def _extract_keywords(self, text: str) -> List[Tuple[str, int]]:
        """Extract meaningful keywords from text with frequencies."""
        # Extract words and bigrams
        words = re.findall(r'\b[a-zA-Z][a-zA-Z0-9+#.]{2,}\b', text.lower())
        
        # Filter stop words
        stop_words = {
            'the', 'and', 'for', 'with', 'that', 'this', 'from', 'have',
            'been', 'were', 'they', 'will', 'would', 'could', 'should',
            'about', 'also', 'into', 'more', 'some', 'such', 'than',
            'then', 'them', 'these', 'what', 'when', 'where', 'which',
            'who', 'how', 'all', 'any', 'each', 'every', 'both', 'few',
            'most', 'other', 'only', 'own', 'same', 'very', 'just',
        }
        
        filtered = [w for w in words if w not in stop_words and len(w) > 2]
        
        # Count frequencies
        word_counts = Counter(filtered)
        
        # Also extract bigrams
        bigrams = []
        for i in range(len(filtered) - 1):
            bigram = f"{filtered[i]} {filtered[i+1]}"
            if len(bigram) > 5:
                bigrams.append(bigram)
        
        bigram_counts = Counter(bigrams)
        
        # Combine and sort
        all_keywords = list(word_counts.most_common(50))
        all_keywords.extend(bigram_counts.most_common(25))
        
        return sorted(all_keywords, key=lambda x: x[1], reverse=True)[:75]
    
    def _determine_priority(
        self, keyword: str, frequency: int, all_keywords: List[Tuple[str, int]]
    ) -> str:
        """Determine priority level for a missing keyword."""
        # High frequency in JD = higher priority
        if frequency >= 3:
            return 'Critical'
        elif frequency >= 2:
            return 'Important'
        
        # Technical terms are higher priority
        technical_patterns = [
            r'^[A-Z]', r'\d', r'\.net', r'\.js', r'\+$', r'#$',
            r'sql', r'api', r'aws', r'azure', r'docker', r'python',
        ]
        
        for pattern in technical_patterns:
            if re.search(pattern, keyword, re.IGNORECASE):
                return 'Important'
        
        # Check if it's one of the top keywords
        top_keywords = [k[0] for k in all_keywords[:10]]
        if keyword in top_keywords:
            return 'Critical'
        
        return 'Nice-to-have'
    
    def _generate_integration_suggestions(
        self,
        missing_keywords: List[Dict],
        resume_text: str,
        job_description: str
    ) -> List[Dict[str, Any]]:
        """Generate natural integration suggestions for missing keywords."""
        suggestions = []
        
        # Extract sections from resume
        from utils.text_processing import extract_sections
        sections = extract_sections(resume_text)
        
        for kw_info in missing_keywords[:10]:
            keyword = kw_info['keyword']
            
            # Determine best section for this keyword
            best_section = self._find_best_section(keyword, sections)
            
            # Generate integration suggestion
            suggestion = {
                'keyword': keyword,
                'priority': kw_info['priority'],
                'target_section': best_section,
                'suggestion_text': self._craft_suggestion(keyword, best_section, resume_text),
                'context': self._find_context_for_keyword(keyword, resume_text),
            }
            
            suggestions.append(suggestion)
        
        return suggestions
    
    def _find_best_section(self, keyword: str, sections: Dict[str, str]) -> str:
        """Find the best resume section for a keyword."""
        # Section placement rules
        technical_sections = ['skills', 'technical skills', 'technologies', 'tools']
        experience_sections = ['experience', 'work experience', 'employment']
        education_sections = ['education', 'academic', 'certifications']
        
        keyword_lower = keyword.lower()
        
        # Technical keywords → Skills section
        if any(tech in keyword_lower for tech in ['sql', 'python', 'java', 'aws', 'api', 'docker']):
            for section in technical_sections:
                if section in sections:
                    return section
        
        # Certification keywords → Education/Certifications
        if any(cert in keyword_lower for cert in ['certified', 'certification', 'license']):
            for section in education_sections:
                if section in sections:
                    return section
        
        # Default to Experience or first available section
        for section in experience_sections:
            if section in sections:
                return section
        
        return list(sections.keys())[0] if sections else 'Experience'
    
    def _craft_suggestion(
        self, keyword: str, section: str, resume_text: str
    ) -> str:
        """Craft a natural integration suggestion."""
        templates = {
            'skills': f'Add "{keyword}" to your Skills/Core Competencies section',
            'experience': f'Incorporate "{keyword}" into a relevant experience bullet point. Example: "Utilized {keyword} to..." or "Implemented {keyword}-based solution for..."',
            'summary': f'Reference "{keyword}" in your Professional Summary to catch ATS attention early',
            'education': f'List "{keyword}" under relevant certifications or training',
        }
        
        return templates.get(section, f'Integrate "{keyword}" naturally into your resume content')
    
    def _find_context_for_keyword(self, keyword: str, resume_text: str) -> Optional[str]:
        """Find existing context where a keyword could be integrated."""
        # Find sentences that might relate to the keyword
        sentences = re.split(r'[.!?\n]', resume_text)
        
        keyword_parts = keyword.lower().split()
        
        for sentence in sentences:
            sentence_lower = sentence.lower()
            # Check if any part of the keyword appears in the sentence
            if any(part in sentence_lower for part in keyword_parts):
                return sentence.strip()[:100]
        
        return None
    
    def _calculate_density(self, text: str) -> Dict[str, Any]:
        """Calculate keyword density metrics."""
        words = text.split()
        total_words = len(words)
        
        # Count keyword occurrences (simplified)
        unique_words = len(set(w.lower() for w in words))
        
        return {
            'total_words': total_words,
            'unique_words': unique_words,
            'diversity_ratio': round(unique_words / max(total_words, 1), 2),
            'optimal_range': '250-750 words for standard resume',
            'current_status': 'Good' if 250 <= total_words <= 750 else 'Too short' if total_words < 250 else 'Too long',
        }
    
    def process_resume(
        self,
        resume_text: str,
        job_description: Optional[str] = None,
        additional_context: Optional[Dict] = None
    ) -> AgentResponse:
        """Process a resume for keyword optimization."""
        if not job_description:
            return AgentResponse(
                content="No job description provided for keyword analysis.",
                agent_name=self.name,
                confidence_score=0.0,
                tokens_used=0,
                processing_time=0.0,
            )
        
        analysis = self.analyze_keyword_gaps(resume_text, job_description)
        
        # Format results as readable text
        lines = [
            "## KEYWORD OPTIMIZATION ANALYSIS",
            f"**Match Score:** {analysis['match_score']}%",
            f"**Keywords Matched:** {analysis['matched_count']} of {analysis['total_jd_keywords']}",
            f"**Missing Keywords:** {analysis['missing_count']}",
            "",
            "### Top Missing Keywords (Priority Order):",
        ]
        
        for kw in analysis['missing_keywords'][:10]:
            priority_emoji = {
                'Critical': '🔴',
                'Important': '🟡',
                'Nice-to-have': '🟢',
            }
            emoji = priority_emoji.get(kw['priority'], '⚪')
            lines.append(f"- {emoji} **{kw['keyword']}** ({kw['priority']}) - appears {kw['jd_frequency']}x in job description")
        
        lines.extend([
            "",
            "### Integration Suggestions:",
        ])
        
        for suggestion in analysis['integration_suggestions'][:5]:
            lines.append(f"- **{suggestion['keyword']}**: {suggestion['suggestion_text']}")
        
        lines.extend([
            "",
            f"### Keyword Density:",
            f"- Total words: {analysis['keyword_density']['total_words']}",
            f"- Status: {analysis['keyword_density']['current_status']}",
            f"- Unique words ratio: {analysis['keyword_density']['diversity_ratio']}",
        ])
        
        return AgentResponse(
            content='\n'.join(lines),
            agent_name=self.name,
            confidence_score=0.85,
            tokens_used=len('\n'.join(lines).split()),
            processing_time=0.0,
            metadata={'analysis': analysis},
        )