"""MCP server integration package."""
"""
CV Architect Pro - MCP Server Layer
Tool integration layer following Model Context Protocol patterns.

Provides standardized interfaces for:
- Stateless MCP Servers: PDF parsing, ATS scoring, grammar checking,
  keyword extraction, LinkedIn parsing, multi-language support
- Persistent MCP Servers: Domain model management, template database,
  user profile management, training pipeline
"""

from .stateless.pdf_parser import PDFParserServer
from .stateless.ats_scorer import ATSScoringServer
from .stateless.grammar_checker import GrammarCheckServer
from .stateless.keyword_extractor import KeywordExtractionServer
from .stateless.linkedin_parser import LinkedInParserServer
from .stateless.multi_language import MultiLanguageServer

__all__ = [
    'PDFParserServer',
    'ATSScoringServer',
    'GrammarCheckServer',
    'KeywordExtractionServer',
    'LinkedInParserServer',
    'MultiLanguageServer',
]

__version__ = '1.0.0'