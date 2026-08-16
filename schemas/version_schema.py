"""
CV Architect Pro - Version Schemas
Pydantic models for resume version history validation.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class VersionCreateSchema(BaseModel):
    """Schema for creating a resume version."""
    resume_id: str = Field(..., description="Parent resume ID")
    content: str = Field(..., min_length=50, description="Version content")
    domain: Optional[str] = Field(None)
    template: Optional[str] = Field(None)
    ats_score: Optional[float] = Field(None, ge=0, le=100)
    change_description: Optional[str] = Field(None, max_length=500)


class VersionCompareSchema(BaseModel):
    """Schema for comparing two versions."""
    version_id_1: str = Field(..., description="First version ID")
    version_id_2: str = Field(..., description="Second version ID")


class VersionSchema(BaseModel):
    """Schema for version response."""
    id: str
    resume_id: str
    version_number: int
    content: str
    domain: Optional[str] = None
    template: Optional[str] = None
    ats_score: Optional[float] = None
    word_count: Optional[int] = None
    change_description: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class VersionCompareResultSchema(BaseModel):
    """Schema for version comparison result."""
    version_1: Dict[str, Any]
    version_2: Dict[str, Any]
    differences: Dict[str, Any]
    compared_at: datetime = Field(default_factory=datetime.utcnow)


class VersionTrendSchema(BaseModel):
    """Schema for version trend data."""
    versions: List[Dict[str, Any]]
    total_versions: int
    score_improvement: Optional[float] = None
    word_count_trend: Optional[str] = None


class VersionRestoreSchema(BaseModel):
    """Schema for version restoration."""
    restored_from_version: int
    new_version_number: int
    restored_content: str
    restored_at: datetime = Field(default_factory=datetime.utcnow)