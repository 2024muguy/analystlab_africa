"""
CV Architect Pro - Resume Schemas
Pydantic models for resume validation.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class ResumeCreateSchema(BaseModel):
    """Schema for creating a resume."""
    content: str = Field(..., min_length=50, description="Resume text content")
    title: Optional[str] = Field(None, max_length=255)
    job_description: Optional[str] = Field(None, description="Target job description")
    template: str = Field(default="basic", description="CV template to use")
    domain: Optional[str] = Field(None, description="Industry domain")


class ResumeUpdateSchema(BaseModel):
    """Schema for updating a resume."""
    content: Optional[str] = None
    title: Optional[str] = None
    is_current: Optional[bool] = None
    metadata_json: Optional[Dict[str, Any]] = None


class ResumeSchema(BaseModel):
    """Schema for resume response."""
    id: str
    user_id: str
    title: Optional[str]
    content: str
    original_content: Optional[str]
    domain: Optional[str]
    template: Optional[str]
    ats_score: Optional[float]
    word_count: Optional[int]
    is_current: bool
    metadata_json: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True