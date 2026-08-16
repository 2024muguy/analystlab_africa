"""
CV Architect Pro - Grammar Refinement Agent
Refinement agent for improving resume grammar, style, and readability.

Handles:
- Grammar and spelling checking
- Sentence structure improvement
- Passive to active voice conversion
- Readability scoring and optimization
- Consistency checking
- Professional tone enforcement
"""

import re
import logging
from typing import Dict, List, Any, Tuple, Optional

from ..base_agent import BaseAgent, AgentConfig, AgentResponse

logger = logging.getLogger(__name__)


class GrammarRefinementAgent(BaseAgent):
    """
    Specialized agent for grammar and style refinement.
    
    Provides comprehensive text improvement including:
    - Spelling correction
    - Grammar checking
    - Style consistency
    - Readability optimization
    - Professional tone enforcement
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize the Grammar Refinement Agent."""
        config = AgentConfig(
            name="GrammarRefinementAgent",
            domain="General",
            description="Refines resume grammar, style, and readability",
            system_prompt="""You are a professional resume editor specializing in grammar and style. Your role is to improve resume text by correcting grammar errors, enhancing sentence structure, converting passive voice to active voice, and ensuring professional tone throughout.

REFINEMENT RULES:
1. Fix all grammar and spelling errors
2. Convert passive voice to active voice
3. Ensure consistent tense (past tense for previous roles, present for current)
4. Eliminate weak phrases: "responsible for", "worked on", "helped with"
5. Replace weak verbs with strong action verbs
6. Ensure parallel structure in bullet points
7. Remove filler words and redundancies
8. Keep sentences concise and impactful
9. Maintain professional tone throughout
10. Preserve all factual information and metrics""",
            temperature=0.3,
            max_tokens=3000,
        )
        super().__init__(config)
    
    def refine_text(
        self,
        text: str,
        refinement_level: str = 'standard'
    ) -> Dict[str, Any]:
        """
        Refine resume text for grammar and style.
        
        Args:
            text: Text to refine
            refinement_level: 'light', 'standard', or 'thorough'
            
        Returns:
            Dictionary with refinement results
        """
        issues_found = []
        improvements = []
        
        # Run all checks
        issues_found.extend(self._check_spelling(text))
        issues_found.extend(self._check_passive_voice(text))
        issues_found.extend(self._check_weak_phrases(text))
        issues_found.extend(self._check_tense_consistency(text))
        issues_found.extend(self._check_parallel_structure(text))
        
        # Generate improvements
        improvements.extend(self._suggest_active_voice(text))
        improvements.extend(self._suggest_stronger_verbs(text))
        improvements.extend(self._suggest_conciseness(text))
        
        # Calculate quality scores
        quality_scores = self._calculate_quality_scores(text, issues_found)
        
        return {
            'original_text': text,
            'issues_found': issues_found,
            'total_issues': len(issues_found),
            'improvements': improvements,
            'quality_scores': quality_scores,
            'refinement_level': refinement_level,
        }
    
    def _check_spelling(self, text: str) -> List[Dict[str, Any]]:
        """Check for common spelling mistakes in resume context."""
        issues = []
        
        common_misspellings = {
            'recieve': 'receive',
            'acheive': 'achieve',
            'adress': 'address',
            'begining': 'beginning',
            'buisness': 'business',
            'calender': 'calendar',
            'carreer': 'career',
            'collegue': 'colleague',
            'commitee': 'committee',
            'definately': 'definitely',
            'departement': 'department',
            'enviroment': 'environment',
            'excellant': 'excellent',
            'familar': 'familiar',
            'goverment': 'government',
            'grammer': 'grammar',
            'immediatly': 'immediately',
            'independant': 'independent',
            'knowlege': 'knowledge',
            'liason': 'liaison',
            'maintanance': 'maintenance',
            'managment': 'management',
            'negociate': 'negotiate',
            'occured': 'occurred',
            'oppurtunity': 'opportunity',
            'orginization': 'organization',
            'permenant': 'permanent',
            'proffesional': 'professional',
            'recieved': 'received',
            'recomend': 'recommend',
            'responsability': 'responsibility',
            'seperate': 'separate',
            'succesful': 'successful',
            'supervisor': 'supervisor',
            'unfortunatly': 'unfortunately',
            'writting': 'writing',
        }
        
        words = text.split()
        for i, word in enumerate(words):
            clean_word = word.lower().strip('.,;:!?()[]{}"\'-•')
            if clean_word in common_misspellings:
                issues.append({
                    'type': 'spelling',
                    'severity': 'error',
                    'word': clean_word,
                    'correction': common_misspellings[clean_word],
                    'position': i,
                })
        
        return issues
    
    def _check_passive_voice(self, text: str) -> List[Dict[str, Any]]:
        """Detect passive voice constructions."""
        issues = []
        
        passive_patterns = [
            (r'\b(?:was|were)\s+(\w+(?:ed|en|d|t))\b', 'past passive'),
            (r'\b(?:is|are|am|be|been|being)\s+(\w+(?:ed|en|d|t))\b', 'present passive'),
            (r'\b(?:has|have|had) been\s+(\w+(?:ed|en|d|t))\b', 'perfect passive'),
        ]
        
        for pattern, passive_type in passive_patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                issues.append({
                    'type': 'passive_voice',
                    'severity': 'suggestion',
                    'matched_text': match.group(0),
                    'passive_type': passive_type,
                    'position': match.start(),
                    'suggestion': 'Consider active voice for stronger impact',
                })
        
        return issues[:15]
    
    def _check_weak_phrases(self, text: str) -> List[Dict[str, Any]]:
        """Check for weak phrases that should be replaced."""
        issues = []
        
        weak_phrases = {
            'responsible for': 'Use strong action verb instead',
            'worked on': 'Use specific verb: Developed, Implemented, Managed',
            'helped with': 'Use: Assisted, Supported, Contributed to',
            'participated in': 'Use: Contributed to, Engaged in, Took part in',
            'assisted with': 'Use: Supported, Facilitated, Aided',
            'involved in': 'Use: Engaged in, Participated in, Contributed to',
            'handled': 'Use more specific verb: Managed, Processed, Resolved',
            'did': 'Use specific action verb',
            'made': 'Use: Created, Developed, Produced, Generated',
            'got': 'Use: Obtained, Achieved, Received, Secured',
        }
        
        text_lower = text.lower()
        for phrase, suggestion in weak_phrases.items():
            for match in re.finditer(re.escape(phrase), text_lower):
                issues.append({
                    'type': 'weak_phrase',
                    'severity': 'suggestion',
                    'phrase': phrase,
                    'suggestion': suggestion,
                    'position': match.start(),
                })
        
        return issues
    
    def _check_tense_consistency(self, text: str) -> List[Dict[str, Any]]:
        """Check for inconsistent verb tenses."""
        issues = []
        
        # Check for mixing past and present tense in bullet points
        bullet_pattern = r'[•\-\*]\s*(.*?)(?=\n[•\-\*]|\n\n|$)'
        bullets = re.findall(bullet_pattern, text, re.DOTALL)
        
        for bullet in bullets:
            # Check if bullet has mixed tenses
            past_verbs = len(re.findall(r'\b(?:ed|d)\b', bullet))
            present_verbs = len(re.findall(r'\b(?:ing)\b', bullet))
            
            if past_verbs > 0 and present_verbs > 0:
                issues.append({
                    'type': 'tense_consistency',
                    'severity': 'suggestion',
                    'text': bullet.strip()[:100],
                    'suggestion': 'Use consistent tense within each section. Past tense for previous roles, present for current role.',
                })
        
        return issues[:5]
    
    def _check_parallel_structure(self, text: str) -> List[Dict[str, Any]]:
        """Check for parallel structure in bullet points."""
        issues = []
        
        bullet_pattern = r'[•\-\*]\s*(.*?)(?=\n[•\-\*]|\n\n|$)'
        bullets = re.findall(bullet_pattern, text, re.DOTALL)
        
        # Group bullets by section (assume consecutive bullets are same section)
        current_section_bullets = []
        for bullet in bullets:
            bullet_clean = bullet.strip()
            if bullet_clean:
                current_section_bullets.append(bullet_clean)
            else:
                if len(current_section_bullets) > 2:
                    # Check parallelism in this group
                    first_words = [b.split()[0] if b.split() else '' for b in current_section_bullets]
                    unique_starts = len(set(w.lower() for w in first_words if w))
                    
                    if unique_starts > len(first_words) * 0.7:
                        issues.append({
                            'type': 'parallel_structure',
                            'severity': 'suggestion',
                            'bullet_count': len(current_section_bullets),
                            'suggestion': 'Start bullet points with consistent verb forms for better readability',
                        })
                
                current_section_bullets = []
        
        return issues[:3]
    
    def _suggest_active_voice(self, text: str) -> List[Dict[str, str]]:
        """Generate active voice conversion suggestions."""
        suggestions = []
        
        # Common passive to active conversions
        conversions = [
            (r'was (managed|led|developed|created|designed|implemented) by', r'\1'),
            (r'were (managed|led|developed|created|designed|implemented) by', r'\1'),
            (r'was responsible for', 'Managed'),
            (r'was involved in', 'Participated in'),
        ]
        
        for pattern, replacement in conversions:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                suggestions.append({
                    'type': 'active_voice',
                    'pattern_found': pattern,
                    'occurrences': len(matches),
                    'suggestion': f'Replace passive "{pattern}" with active voice',
                })
        
        return suggestions
    
    def _suggest_stronger_verbs(self, text: str) -> List[Dict[str, str]]:
        """Suggest stronger action verbs."""
        suggestions = []
        
        verb_upgrades = {
            'worked': 'Collaborated, Executed, Implemented, Performed',
            'did': 'Accomplished, Completed, Executed, Performed',
            'made': 'Created, Developed, Established, Generated',
            'used': 'Applied, Deployed, Leveraged, Utilized',
            'got': 'Achieved, Attained, Earned, Secured',
        }
        
        text_lower = text.lower()
        for weak_verb, strong_alternatives in verb_upgrades.items():
            count = len(re.findall(rf'\b{weak_verb}\b', text_lower))
            if count > 0:
                suggestions.append({
                    'type': 'verb_upgrade',
                    'weak_verb': weak_verb,
                    'occurrences': count,
                    'strong_alternatives': strong_alternatives,
                    'suggestion': f'Replace "{weak_verb}" ({count}x) with stronger verb',
                })
        
        return suggestions
    
    def _suggest_conciseness(self, text: str) -> List[Dict[str, str]]:
        """Suggest conciseness improvements."""
        suggestions = []
        
        wordy_phrases = {
            'in order to': 'to',
            'due to the fact that': 'because',
            'at this point in time': 'currently',
            'in the event that': 'if',
            'a majority of': 'most',
            'a large number of': 'many',
            'has the ability to': 'can',
            'is able to': 'can',
            'on a daily basis': 'daily',
        }
        
        text_lower = text.lower()
        for wordy, concise in wordy_phrases.items():
            if wordy in text_lower:
                suggestions.append({
                    'type': 'conciseness',
                    'wordy_phrase': wordy,
                    'concise_alternative': concise,
                    'suggestion': f'Replace "{wordy}" with "{concise}"',
                })
        
        return suggestions
    
    def _calculate_quality_scores(
        self, text: str, issues: List[Dict]
    ) -> Dict[str, Any]:
        """Calculate quality scores for the text."""
        words = text.split()
        sentences = re.split(r'[.!?]+', text)
        sentences = [s for s in sentences if s.strip()]
        
        # Readability (Flesch-Kincaid simplified)
        avg_words_per_sentence = len(words) / max(len(sentences), 1)
        readability = max(0, 100 - (avg_words_per_sentence * 2))
        
        # Issue density
        issue_density = len(issues) / max(len(words), 1) * 100
        
        # Overall quality
        grammar_score = max(0, 100 - (len([i for i in issues if i['type'] == 'spelling']) * 10))
        style_score = max(0, 100 - (len([i for i in issues if i['type'] in ('passive_voice', 'weak_phrase')]) * 5))
        
        overall = (grammar_score * 0.4) + (style_score * 0.3) + (min(readability, 100) * 0.3)
        
        return {
            'overall_quality': round(overall, 1),
            'grammar_score': round(grammar_score, 1),
            'style_score': round(style_score, 1),
            'readability': round(readability, 1),
            'issue_density': round(issue_density, 1),
            'total_words': len(words),
            'total_sentences': len(sentences),
            'avg_words_per_sentence': round(avg_words_per_sentence, 1),
        }
    
    def process_resume(
        self,
        resume_text: str,
        job_description: Optional[str] = None,
        additional_context: Optional[Dict] = None
    ) -> AgentResponse:
        """Process a resume for grammar refinement."""
        refinement = self.refine_text(resume_text)
        
        lines = [
            "## GRAMMAR & STYLE REFINEMENT",
            f"**Overall Quality Score:** {refinement['quality_scores']['overall_quality']}%",
            "",
            f"### Issues Found: {refinement['total_issues']}",
        ]
        
        # Categorize issues
        by_type = {}
        for issue in refinement['issues_found']:
            issue_type = issue['type']
            if issue_type not in by_type:
                by_type[issue_type] = []
            by_type[issue_type].append(issue)
        
        for issue_type, type_issues in by_type.items():
            lines.append(f"\n**{issue_type.replace('_', ' ').title()}** ({len(type_issues)} issues):")
            for issue in type_issues[:3]:
                lines.append(f"- {issue.get('suggestion', issue.get('word', issue.get('phrase', '')))}")
        
        lines.extend([
            "",
            "### Improvement Suggestions:",
        ])
        
        for improvement in refinement['improvements'][:5]:
            lines.append(f"- {improvement['suggestion']}")
        
        lines.extend([
            "",
            "### Quality Metrics:",
            f"- Grammar Score: {refinement['quality_scores']['grammar_score']}%",
            f"- Style Score: {refinement['quality_scores']['style_score']}%",
            f"- Readability: {refinement['quality_scores']['readability']}%",
            f"- Words: {refinement['quality_scores']['total_words']}",
            f"- Avg Words/Sentence: {refinement['quality_scores']['avg_words_per_sentence']}",
        ])
        
        return AgentResponse(
            content='\n'.join(lines),
            agent_name=self.name,
            confidence_score=0.85,
            tokens_used=len('\n'.join(lines).split()),
            processing_time=0.0,
            metadata={'refinement': refinement},
        )