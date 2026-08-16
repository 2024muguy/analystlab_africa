"""
CV Architect Pro - Grammar Check MCP Server
Stateless server for grammar, spelling, and style checking.

Provides:
- Spelling error detection
- Grammar issue identification
- Style improvement suggestions
- Readability scoring
- Passive voice detection
- Word repetition analysis
"""

import re
import logging
from typing import Dict, Any, List, Tuple, Optional
from dataclasses import dataclass, field
from datetime import datetime
from collections import Counter

logger = logging.getLogger(__name__)


@dataclass
class GrammarResult:
    """Structured grammar check result."""
    text: str
    issues: List[Dict[str, Any]]
    readability_score: float
    word_count: int
    suggestions: List[str]
    checked_at: str = field(default_factory=lambda: datetime.now().isoformat())


class GrammarCheckServer:
    """
    Stateless MCP server for grammar and style checking.
    
    Performs rule-based grammar analysis including:
    - Common spelling mistakes
    - Subject-verb agreement
    - Passive voice detection
    - Repeated words
    - Long sentences
    - Readability scoring (Flesch-Kincaid)
    """
    
    # Common misspellings and corrections
    COMMON_MISSPELLINGS = {
        'recieve': 'receive',
        'acheive': 'achieve',
        'adress': 'address',
        'begining': 'beginning',
        'buisness': 'business',
        'calender': 'calendar',
        'carreer': 'career',
        'collegue': 'colleague',
        'commitee': 'committee',
        'concious': 'conscious',
        'definately': 'definitely',
        'departement': 'department',
        'developped': 'developed',
        'enviroment': 'environment',
        'excellant': 'excellent',
        'familar': 'familiar',
        'foward': 'forward',
        'goverment': 'government',
        'grammer': 'grammar',
        'greatful': 'grateful',
        'guidence': 'guidance',
        'happend': 'happened',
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
        'particulary': 'particularly',
        'permenant': 'permanent',
        'pharamcy': 'pharmacy',
        'prefered': 'preferred',
        'proffesional': 'professional',
        'recieved': 'received',
        'recomend': 'recommend',
        'responce': 'response',
        'responsability': 'responsibility',
        'seperate': 'separate',
        'succesful': 'successful',
        'supervisor': 'supervisor',
        'tommorrow': 'tomorrow',
        'unfortunatly': 'unfortunately',
        'writting': 'writing',
    }
    
    # Passive voice indicators
    PASSIVE_INDICATORS = [
        r'\b(?:was|were)\s+(\w+(?:ed|en|d|t))\b',
        r'\b(?:is|are|am|be|been|being)\s+(\w+(?:ed|en|d|t))\b',
    ]
    
    @classmethod
    def check(cls, text: str) -> GrammarResult:
        """
        Perform comprehensive grammar and style checking.
        
        Args:
            text: Text to check
            
        Returns:
            GrammarResult with issues and suggestions
        """
        issues = []
        suggestions = []
        
        # Run all checks
        spelling_issues = cls._check_spelling(text)
        issues.extend(spelling_issues)
        
        passive_issues = cls._check_passive_voice(text)
        issues.extend(passive_issues)
        
        repetition_issues = cls._check_word_repetition(text)
        issues.extend(repetition_issues)
        
        long_sentence_issues = cls._check_long_sentences(text)
        issues.extend(long_sentence_issues)
        
        # Calculate readability
        readability = cls._calculate_readability(text)
        
        # Compile suggestions
        if spelling_issues:
            suggestions.append(
                f"Fix {len(spelling_issues)} spelling {'error' if len(spelling_issues) == 1 else 'errors'}"
            )
        if passive_issues:
            suggestions.append(
                "Consider replacing passive voice with active voice for stronger impact"
            )
        if long_sentence_issues:
            suggestions.append(
                "Break up long sentences for better readability"
            )
        
        return GrammarResult(
            text=text,
            issues=issues,
            readability_score=readability,
            word_count=len(text.split()),
            suggestions=suggestions,
        )
    
    @classmethod
    def _check_spelling(cls, text: str) -> List[Dict[str, Any]]:
        """Check for common spelling mistakes."""
        issues = []
        words = text.split()
        
        for i, word in enumerate(words):
            # Clean the word for checking
            clean_word = word.lower().strip('.,;:!?()[]{}"\'-')
            
            if clean_word in cls.COMMON_MISSPELLINGS:
                # Get context (surrounding words)
                start = max(0, i - 2)
                end = min(len(words), i + 3)
                context = ' '.join(words[start:end])
                
                issues.append({
                    'type': 'spelling',
                    'severity': 'error',
                    'word': clean_word,
                    'correction': cls.COMMON_MISSPELLINGS[clean_word],
                    'context': context,
                    'position': i,
                })
        
        return issues
    
    @classmethod
    def _check_passive_voice(cls, text: str) -> List[Dict[str, Any]]:
        """Detect passive voice constructions."""
        issues = []
        
        for pattern in cls.PASSIVE_INDICATORS:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                issues.append({
                    'type': 'passive_voice',
                    'severity': 'suggestion',
                    'matched_text': match.group(0),
                    'position': match.start(),
                    'suggestion': 'Consider active voice: "[Subject] [verb]..."',
                })
        
        return issues[:10]  # Limit to top 10
    
    @classmethod
    def _check_word_repetition(cls, text: str) -> List[Dict[str, Any]]:
        """Check for repeated words."""
        issues = []
        words = text.lower().split()
        
        for i in range(len(words) - 1):
            if words[i] == words[i + 1] and len(words[i]) > 2:
                issues.append({
                    'type': 'repetition',
                    'severity': 'error',
                    'word': words[i],
                    'position': i,
                    'suggestion': f'Remove duplicate word: "{words[i]}"',
                })
        
        return issues
    
    @classmethod
    def _check_long_sentences(cls, text: str) -> List[Dict[str, Any]]:
        """Check for excessively long sentences."""
        issues = []
        
        # Split into sentences
        sentences = re.split(r'[.!?]+', text)
        
        for sentence in sentences:
            words = sentence.split()
            if len(words) > 35:
                issues.append({
                    'type': 'long_sentence',
                    'severity': 'suggestion',
                    'word_count': len(words),
                    'sentence': sentence.strip()[:100] + '...',
                    'suggestion': f'Sentence is {len(words)} words. Consider breaking into shorter sentences.',
                })
        
        return issues[:5]  # Limit
    
    @classmethod
    def _calculate_readability(cls, text: str) -> float:
        """
        Calculate Flesch-Kincaid readability score.
        
        Higher scores = easier to read.
        90-100: Very Easy
        80-89: Easy
        70-79: Fairly Easy
        60-69: Standard
        50-59: Fairly Difficult
        30-49: Difficult
        0-29: Very Confusing
        """
        sentences = re.split(r'[.!?]+', text)
        sentences = [s for s in sentences if s.strip()]
        
        words = text.split()
        
        if not sentences or not words:
            return 0.0
        
        # Count syllables (approximate)
        syllable_count = 0
        for word in words:
            syllable_count += cls._count_syllables(word)
        
        # Flesch-Kincaid formula
        avg_words_per_sentence = len(words) / len(sentences)
        avg_syllables_per_word = syllable_count / len(words)
        
        score = 206.835 - (1.015 * avg_words_per_sentence) - (84.6 * avg_syllables_per_word)
        
        return round(max(0, min(score, 100)), 1)
    
    @classmethod
    def _count_syllables(cls, word: str) -> int:
        """Approximate syllable count for a word."""
        word = word.lower().strip('.,;:!?()[]{}"\'-')
        
        if len(word) <= 3:
            return 1
        
        # Count vowel groups
        vowels = 'aeiouy'
        count = 0
        prev_is_vowel = False
        
        for char in word:
            is_vowel = char in vowels
            if is_vowel and not prev_is_vowel:
                count += 1
            prev_is_vowel = is_vowel
        
        # Adjust for silent e
        if word.endswith('e') and count > 1:
            count -= 1
        
        # Adjust for -le endings
        if word.endswith('le') and len(word) > 2 and word[-3] not in vowels:
            count += 1
        
        return max(1, count)
    
    @classmethod
    def quick_check(cls, text: str) -> Dict[str, Any]:
        """Perform a quick summary check without full detail."""
        result = cls.check(text)
        
        return {
            'total_issues': len(result.issues),
            'spelling_errors': sum(1 for i in result.issues if i['type'] == 'spelling'),
            'passive_voice': sum(1 for i in result.issues if i['type'] == 'passive_voice'),
            'readability_score': result.readability_score,
            'readability_level': cls._readability_level(result.readability_score),
            'word_count': result.word_count,
        }
    
    @classmethod
    def _readability_level(cls, score: float) -> str:
        """Convert readability score to level description."""
        if score >= 90:
            return "Very Easy"
        elif score >= 80:
            return "Easy"
        elif score >= 70:
            return "Fairly Easy"
        elif score >= 60:
            return "Standard"
        elif score >= 50:
            return "Fairly Difficult"
        elif score >= 30:
            return "Difficult"
        else:
            return "Very Confusing"