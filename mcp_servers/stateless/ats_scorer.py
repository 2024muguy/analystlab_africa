"""
CV Architect Pro - ATS Scoring MCP Server
Stateless server for scoring resumes against job descriptions.

Provides comprehensive ATS (Applicant Tracking System) compatibility scoring:
- Keyword match analysis
- Format compatibility checking
- Section completeness validation
- Action verb strength assessment
- Quantifiable metrics detection
- Overall match percentage with detailed breakdown
"""

import re
import logging
from typing import Dict, Any, List, Tuple, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
from collections import Counter

logger = logging.getLogger(__name__)


@dataclass
class ATSScoreResult:
    """Structured ATS scoring result."""
    overall_score: float
    breakdown: Dict[str, Any]
    matched_keywords: List[str]
    missing_keywords: List[str]
    suggestions: List[str]
    ats_friendly: bool
    estimated_ranking: str
    scoring_method: str
    scored_at: str = field(default_factory=lambda: datetime.now().isoformat())


class ATSScoringServer:
    """
    Stateless MCP server for ATS compatibility scoring.
    
    Analyzes resumes against job descriptions using:
    - TF-IDF vectorization for content similarity
    - Keyword extraction and matching
    - Format analysis for ATS compatibility
    - Section completeness checking
    - Action verb strength assessment
    - Quantifiable metrics detection
    
    Each invocation is independent with no stored state.
    """
    
    # Common words to exclude from keyword matching
    STOP_WORDS = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'from', 'is', 'are', 'was', 'were', 'be', 'been',
        'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
        'shall', 'should', 'may', 'might', 'must', 'can', 'could', 'this',
        'that', 'these', 'those', 'i', 'me', 'my', 'we', 'our', 'you', 'your',
        'he', 'she', 'it', 'they', 'them', 'what', 'which', 'who', 'whom',
        'when', 'where', 'why', 'how', 'all', 'each', 'every', 'both', 'few',
        'more', 'most', 'other', 'some', 'such', 'only', 'own', 'same', 'so',
        'than', 'too', 'very', 'just', 'about', 'also', 'if', 'then', 'now',
    }
    
    # Section headers expected in ATS-friendly resumes
    REQUIRED_SECTIONS = ['experience', 'education', 'skills']
    
    # Strong action verbs (partial list)
    STRONG_VERBS = {
        'achieved', 'administered', 'analyzed', 'architected', 'automated',
        'built', 'chaired', 'coordinated', 'created', 'decreased', 'delivered',
        'designed', 'developed', 'directed', 'engineered', 'established',
        'executed', 'generated', 'grew', 'implemented', 'improved', 'increased',
        'initiated', 'integrated', 'launched', 'led', 'managed', 'mentored',
        'negotiated', 'optimized', 'orchestrated', 'oversaw', 'pioneered',
        'reduced', 'resolved', 'spearheaded', 'streamlined', 'transformed',
    }
    
    # Weak verbs to flag
    WEAK_VERBS = {
        'was', 'were', 'did', 'made', 'had', 'got', 'worked on', 'helped',
        'responsible for', 'participated in', 'assisted with', 'involved in',
    }
    
    @classmethod
    def score(
        cls,
        resume_text: str,
        job_description: str,
        method: str = 'hybrid'
    ) -> ATSScoreResult:
        """
        Score a resume against a job description.
        
        Args:
            resume_text: The resume content
            job_description: The target job description
            method: Scoring method - 'computational', 'heuristic', or 'hybrid'
            
        Returns:
            ATSScoreResult with detailed scoring
        """
        if not resume_text or not job_description:
            return ATSScoreResult(
                overall_score=0.0,
                breakdown={},
                matched_keywords=[],
                missing_keywords=[],
                suggestions=["Both resume and job description are required for scoring"],
                ats_friendly=False,
                estimated_ranking="N/A",
                scoring_method=method,
            )
        
        # Run all scoring modules
        keyword_score, keyword_details = cls._score_keywords(resume_text, job_description)
        format_score, format_details = cls._score_format(resume_text)
        content_score, content_details = cls._score_content(resume_text, job_description)
        verb_score, verb_details = cls._score_action_verbs(resume_text)
        metrics_score, metrics_details = cls._score_quantifiable_metrics(resume_text)
        
        # Weighted overall score
        weights = {
            'keyword_match': 0.35,
            'format': 0.20,
            'content_similarity': 0.20,
            'action_verbs': 0.15,
            'quantifiable_metrics': 0.10,
        }
        
        overall = (
            keyword_score * weights['keyword_match'] +
            format_score * weights['format'] +
            content_score * weights['content_similarity'] +
            verb_score * weights['action_verbs'] +
            metrics_score * weights['quantifiable_metrics']
        )
        
        overall = round(min(overall, 100), 1)
        
        # Compile suggestions
        suggestions = []
        suggestions.extend(format_details.get('issues', []))
        suggestions.extend(verb_details.get('suggestions', []))
        suggestions.extend(metrics_details.get('suggestions', []))
        suggestions.extend(keyword_details.get('suggestions', []))
        
        # Deduplicate suggestions
        suggestions = list(dict.fromkeys(suggestions))
        
        return ATSScoreResult(
            overall_score=overall,
            breakdown={
                'keyword_match': {
                    'score': round(keyword_score, 1),
                    'weight': weights['keyword_match'],
                    'details': keyword_details,
                },
                'format': {
                    'score': round(format_score, 1),
                    'weight': weights['format'],
                    'details': format_details,
                },
                'content_similarity': {
                    'score': round(content_score, 1),
                    'weight': weights['content_similarity'],
                    'details': content_details,
                },
                'action_verbs': {
                    'score': round(verb_score, 1),
                    'weight': weights['action_verbs'],
                    'details': verb_details,
                },
                'quantifiable_metrics': {
                    'score': round(metrics_score, 1),
                    'weight': weights['quantifiable_metrics'],
                    'details': metrics_details,
                },
            },
            matched_keywords=keyword_details.get('matched', []),
            missing_keywords=keyword_details.get('missing', []),
            suggestions=suggestions,
            ats_friendly=overall >= 70,
            estimated_ranking=cls._estimate_ranking(overall),
            scoring_method=method,
        )
    
    @classmethod
    def _score_keywords(cls, resume: str, job_desc: str) -> Tuple[float, Dict]:
        """Score keyword match between resume and job description."""
        # Extract meaningful words
        resume_words = cls._extract_keywords(resume)
        jd_words = cls._extract_keywords(job_desc)
        
        if not jd_words:
            return 0.0, {'matched': [], 'missing': [], 'match_rate': 0.0, 'suggestions': []}
        
        matched = [w for w in jd_words if w in resume_words]
        missing = [w for w in jd_words if w not in resume_words]
        
        match_rate = len(matched) / len(jd_words) if jd_words else 0
        score = match_rate * 100
        
        suggestions = []
        if missing:
            top_missing = missing[:10]
            suggestions.append(
                f"Add these missing keywords: {', '.join(top_missing[:5])}"
            )
        
        return score, {
            'matched_count': len(matched),
            'missing_count': len(missing),
            'total_jd_keywords': len(jd_words),
            'match_rate': round(match_rate, 3),
            'matched': matched[:20],
            'missing': missing[:20],
            'suggestions': suggestions,
        }
    
    @classmethod
    def _extract_keywords(cls, text: str) -> List[str]:
        """Extract meaningful keywords from text."""
        # Extract words (4+ characters)
        words = re.findall(r'\b[a-zA-Z]{4,}\b', text.lower())
        
        # Filter stop words
        meaningful = [w for w in words if w not in cls.STOP_WORDS]
        
        # Count frequency and return in order
        word_counts = Counter(meaningful)
        return [w for w, _ in word_counts.most_common(100)]
    
    @classmethod
    def _score_format(cls, resume: str) -> Tuple[float, Dict]:
        """Score resume format for ATS compatibility."""
        resume_lower = resume.lower()
        issues = []
        score = 100.0
        
        # Check for required sections
        found_sections = []
        missing_sections = []
        
        for section in cls.REQUIRED_SECTIONS:
            if section in resume_lower:
                found_sections.append(section)
            else:
                missing_sections.append(section)
                score -= 15
                issues.append(f"Missing '{section.title()}' section")
        
        # Check for contact information
        if not re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', resume):
            score -= 10
            issues.append("Missing email address")
        
        if not re.search(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', resume):
            score -= 5
            issues.append("Missing or unclear phone number")
        
        # Check for standard formatting
        if '\t' in resume:
            score -= 3
            issues.append("Contains tab characters (replace with spaces)")
        
        if len(resume) > 10000:
            score -= 5
            issues.append("Resume is too long (aim for 1-2 pages)")
        
        # Check for images/graphics (can't parse, but flag if too short)
        if len(resume.split()) < 100:
            score -= 15
            issues.append("Resume is very short - add more detail")
        
        return max(score, 0), {
            'found_sections': found_sections,
            'missing_sections': missing_sections,
            'total_required': len(cls.REQUIRED_SECTIONS),
            'issues': issues,
            'issues_count': len(issues),
        }
    
    @classmethod
    def _score_content(cls, resume: str, job_desc: str) -> Tuple[float, Dict]:
        """Score content similarity using TF-IDF."""
        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.metrics.pairwise import cosine_similarity
            
            vectorizer = TfidfVectorizer(
                stop_words='english',
                max_features=500,
                ngram_range=(1, 2),
            )
            
            tfidf_matrix = vectorizer.fit_transform([resume, job_desc])
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            
            score = similarity * 100
            
            details = {
                'cosine_similarity': round(similarity, 4),
                'suggestions': [],
            }
            
            if similarity < 0.3:
                details['suggestions'].append(
                    "Content differs significantly from job description. Tailor more closely."
                )
            
            return score, details
            
        except ImportError:
            # Fallback to simple word overlap
            resume_set = set(re.findall(r'\b[a-zA-Z]{4,}\b', resume.lower()))
            jd_set = set(re.findall(r'\b[a-zA-Z]{4,}\b', job_desc.lower()))
            
            if jd_set:
                overlap = len(resume_set & jd_set) / len(jd_set)
            else:
                overlap = 0
            
            return overlap * 100, {
                'word_overlap': round(overlap, 4),
                'method': 'word_overlap_fallback',
                'suggestions': [],
            }
    
    @classmethod
    def _score_action_verbs(cls, resume: str) -> Tuple[float, Dict]:
        """Score the strength of action verbs used."""
        resume_lower = resume.lower()
        words = set(re.findall(r'\b[a-zA-Z]+\b', resume_lower))
        
        # Count strong verbs
        strong_found = [v for v in cls.STRONG_VERBS if v in resume_lower]
        
        # Check for weak verbs
        weak_found = []
        for weak in cls.WEAK_VERBS:
            if weak in resume_lower:
                weak_found.append(weak)
        
        score = min(len(strong_found) * 5, 80)  # Up to 80 for strong verbs
        
        # Penalize weak verbs
        score -= len(weak_found) * 5
        
        score = max(score, 0)
        
        suggestions = []
        if weak_found:
            suggestions.append(
                f"Replace weak phrases: {', '.join(weak_found[:3])}"
            )
        if len(strong_found) < 5:
            suggestions.append(
                "Use more strong action verbs: Led, Developed, Optimized, Launched, Achieved"
            )
        
        return score, {
            'strong_verbs_found': strong_found[:15],
            'strong_verb_count': len(strong_found),
            'weak_phrases_found': weak_found,
            'weak_phrase_count': len(weak_found),
            'suggestions': suggestions,
        }
    
    @classmethod
    def _score_quantifiable_metrics(cls, resume: str) -> Tuple[float, Dict]:
        """Score the presence of quantifiable achievements."""
        # Patterns for quantifiable metrics
        patterns = [
            (r'\d+%', 'percentages'),
            (r'\$\d+', 'dollar_amounts'),
            (r'\d+\s*(?:users|customers|clients|people)', 'user_counts'),
            (r'\d+\s*(?:team|members|reports|staff)', 'team_sizes'),
            (r'\d+\s*(?:million|billion|thousand|K|M|B)', 'large_numbers'),
            (r'increased.*\d+%', 'increase_metrics'),
            (r'reduced.*\d+%', 'reduction_metrics'),
            (r'\d+x', 'multiplier_metrics'),
        ]
        
        found_patterns = []
        for pattern, pattern_name in patterns:
            matches = re.findall(pattern, resume, re.IGNORECASE)
            if matches:
                found_patterns.append(pattern_name)
        
        # Score based on variety of metrics
        score = len(found_patterns) * 12.5  # 12.5 points per pattern type (max 100)
        score = min(score, 100)
        
        suggestions = []
        if len(found_patterns) < 3:
            suggestions.append(
                "Add more quantifiable achievements: percentages, dollar amounts, team sizes, time saved"
            )
        
        return score, {
            'metric_types_found': found_patterns,
            'metric_variety': len(found_patterns),
            'total_possible_types': len(patterns),
            'suggestions': suggestions,
        }
    
    @classmethod
    def _estimate_ranking(cls, score: float) -> str:
        """Estimate application ranking based on ATS score."""
        if score >= 85:
            return "Top 10%"
        elif score >= 70:
            return "Top 25%"
        elif score >= 50:
            return "Top 50%"
        else:
            return "Bottom 50%"
    
    @classmethod
    def get_improvement_plan(cls, result: ATSScoreResult) -> List[Dict[str, Any]]:
        """Generate a prioritized improvement plan from scoring results."""
        plan = []
        
        # Critical issues first
        for suggestion in result.suggestions:
            priority = 'medium'
            if 'missing' in suggestion.lower() or 'add' in suggestion.lower():
                priority = 'high'
            elif 'consider' in suggestion.lower():
                priority = 'low'
            
            plan.append({
                'priority': priority,
                'action': suggestion,
                'impact': 'High' if priority == 'high' else 'Medium' if priority == 'medium' else 'Low',
            })
        
        # Sort by priority
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        plan.sort(key=lambda x: priority_order.get(x['priority'], 1))
        
        return plan