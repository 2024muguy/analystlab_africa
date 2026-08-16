"""
CV Architect Pro - Refinement Agents Package
Specialized agents for content refinement and optimization.

Provides three refinement agents:
- KeywordOptimizationAgent: Analyzes keyword gaps and suggests integration
- GrammarRefinementAgent: Checks grammar, style, and readability
- ATSScoringAgent: Scores resumes for ATS compatibility
"""

from .keyword_agent import KeywordOptimizationAgent
from .grammar_agent import GrammarRefinementAgent
from .ats_scoring_agent import ATSScoringAgent

__all__ = [
    'KeywordOptimizationAgent',
    'GrammarRefinementAgent',
    'ATSScoringAgent',
]

__version__ = '1.0.0'
__author__ = 'AnalystLab Africa'