"""
CV Architect Pro - Cover Letter Schemas
Pydantic models for cover letter validation.
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class CoverLetterCreateSchema(BaseModel):
    """Schema for creating a cover letter."""
    resume_text: str = Field(..., min_length=50, description="Resume content")
    job_description: str = Field(..., min_length=50, description="Target job description")
    tone: str = Field(default="Professional", description="Cover letter tone")
    force_domain: Optional[str] = Field(None, description="Industry domain override")
    resume_id: Optional[str] = Field(None, description="Linked resume ID")


class CoverLetterUpdateSchema(BaseModel):
    """Schema for updating a cover letter."""
    content: Optional[str] = Field(None, description="Updated cover letter content")
    tone: Optional[str] = Field(None)
    is_saved: Optional[bool] = None


class CoverLetterSchema(BaseModel):
    """Schema for cover letter response."""
    id: str
    user_id: str
    resume_id: Optional[str] = None
    job_description: Optional[str] = None
    content: str
    tone: Optional[str] = None
    domain: Optional[str] = None
    confidence_score: Optional[float] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class CoverLetterListSchema(BaseModel):
    """Schema for paginated cover letter list."""
    items: list[CoverLetterSchema]
    total: int
    page: int = 1
    page_size: int = 10