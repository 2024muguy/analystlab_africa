"""
CV Architect Pro - ATS Schemas
Pydantic models for ATS scoring validation.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class ATSScoreBreakdown(BaseModel):
    """Breakdown of ATS score by category."""
    keyword_match: Dict[str, Any] = Field(default_factory=dict)
    format: Dict[str, Any] = Field(default_factory=dict)
    content_similarity: Dict[str, Any] = Field(default_factory=dict)
    action_verbs: Dict[str, Any] = Field(default_factory=dict)
    quantifiable_metrics: Dict[str, Any] = Field(default_factory=dict)


class ATSCreateSchema(BaseModel):
    """Schema for creating an ATS report."""
    resume_text: str = Field(..., min_length=50, description="Resume content to analyze")
    job_description: str = Field(..., min_length=50, description="Target job description")
    resume_id: Optional[str] = Field(None, description="Linked resume ID")
    job_description_id: Optional[str] = Field(None, description="Linked job description ID")


class ATSScoreSchema(BaseModel):
    """Schema for ATS score response."""
    overall_score: float = Field(..., ge=0, le=100)
    breakdown: ATSScoreBreakdown
    matched_keywords: List[str] = Field(default_factory=list)
    missing_keywords: List[str] = Field(default_factory=list)
    suggestions: List[str] = Field(default_factory=list)
    ats_friendly: bool = False
    estimated_ranking: Optional[str] = None
    scored_at: datetime = Field(default_factory=datetime.utcnow)


class ATSReportSchema(BaseModel):
    """Schema for ATS report database response."""
    id: str
    user_id: str
    resume_id: Optional[str] = None
    job_description_id: Optional[str] = None
    overall_score: float
    breakdown: Dict[str, Any]
    matched_keywords: List[str]
    missing_keywords: List[str]
    suggestions: List[str]
    estimated_ranking: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class ATSTrendSchema(BaseModel):
    """Schema for ATS score trend data."""
    data_points: List[Dict[str, Any]]
    average_score: float
    highest_score: float
    lowest_score: float
    improvement: Optional[float] = None
    total_reports: int