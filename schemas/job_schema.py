"""
CV Architect Pro - Job Schemas
Pydantic models for job description validation.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class JobCreateSchema(BaseModel):
    """Schema for creating a job description."""
    content: str = Field(..., min_length=50, description="Job description text")
    title: Optional[str] = Field(None, max_length=255, description="Job title")
    company: Optional[str] = Field(None, max_length=255, description="Company name")
    extract_keywords: bool = Field(default=True, description="Auto-extract keywords on creation")


class JobUpdateSchema(BaseModel):
    """Schema for updating a job description."""
    content: Optional[str] = None
    title: Optional[str] = None
    company: Optional[str] = None
    extracted_keywords: Optional[Dict[str, Any]] = None


class JobKeywordsSchema(BaseModel):
    """Schema for extracted job keywords."""
    technical_skills: List[tuple] = Field(default_factory=list)
    soft_skills: List[tuple] = Field(default_factory=list)
    certifications: List[str] = Field(default_factory=list)
    experience_requirements: Dict[str, Any] = Field(default_factory=dict)
    education_requirements: Dict[str, Any] = Field(default_factory=dict)
    total_keywords: int = 0


class JobSchema(BaseModel):
    """Schema for job description response."""
    id: str
    user_id: str
    title: Optional[str] = None
    company: Optional[str] = None
    content: str
    extracted_keywords: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime
    
    class Config:
        from_attributes = True


class JobListSchema(BaseModel):
    """Schema for paginated job list."""
    items: list[JobSchema]
    total: int
    unique_companies: List[str] = Field(default_factory=list)