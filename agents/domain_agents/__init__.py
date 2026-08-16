"""
CV Architect Pro - Domain Agents Package
Specialized agents for different industry domains.
"""

from .medical_agent import MedicalResumeAgent
from .legal_agent import LegalResumeAgent
from .engineering_agent import EngineeringResumeAgent
from .business_agent import BusinessResumeAgent
from .pr_agent import PublicRelationsAgent
from .academic_agent import AcademicResumeAgent
from .general_agent import GeneralResumeAgent

__all__ = [
    'MedicalResumeAgent',
    'LegalResumeAgent',
    'EngineeringResumeAgent',
    'BusinessResumeAgent',
    'PublicRelationsAgent',
    'AcademicResumeAgent',
    'GeneralResumeAgent',
]