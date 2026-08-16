"""
CV Architect Pro - Pydantic Schemas
Request/response validation schemas for the API layer.
"""

from .resume_schema import ResumeSchema, ResumeCreateSchema, ResumeUpdateSchema
from .job_schema import JobSchema, JobCreateSchema
from .user_schema import UserSchema, UserCreateSchema, UserUpdateSchema
from .ats_schema import ATSReportSchema, ATSScoreSchema
from .cover_letter_schema import CoverLetterSchema, CoverLetterCreateSchema
from .version_schema import VersionSchema, VersionCompareSchema

__all__ = [
    'ResumeSchema',
    'ResumeCreateSchema',
    'ResumeUpdateSchema',
    'JobSchema',
    'JobCreateSchema',
    'UserSchema',
    'UserCreateSchema',
    'UserUpdateSchema',
    'ATSReportSchema',
    'ATSScoreSchema',
    'CoverLetterSchema',
    'CoverLetterCreateSchema',
    'VersionSchema',
    'VersionCompareSchema',
]
