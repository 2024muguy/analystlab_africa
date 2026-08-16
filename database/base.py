"""
CV Architect Pro - Database Base
SQLAlchemy declarative base for all models.
All models are imported to register with Base.metadata before table creation.
"""

from sqlalchemy.orm import declarative_base

Base = declarative_base()

# Import all models to register them with Base.metadata
# This MUST happen before Base.metadata.create_all() is called
from database.models import (
    User,
    Resume,
    ResumeVersion,
    CoverLetter,
    JobDescription,
    ATSReport,
    Skill,
)

__all__ = [
    'Base',
    'User',
    'Resume',
    'ResumeVersion',
    'CoverLetter',
    'JobDescription',
    'ATSReport',
    'Skill',
]
