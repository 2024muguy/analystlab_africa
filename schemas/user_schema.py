"""
CV Architect Pro - User Schemas
Pydantic models for user profile validation.
"""

from pydantic import BaseModel, Field, EmailStr
from typing import Optional, Dict, Any
from datetime import datetime


class UserCreateSchema(BaseModel):
    """Schema for creating a user."""
    email: Optional[str] = Field(None, max_length=255, description="User email address")
    name: Optional[str] = Field(None, max_length=255, description="User display name")
    preferences: Optional[Dict[str, Any]] = Field(
        default_factory=lambda: {
            "default_template": "basic",
            "default_language": "en",
            "auto_approve": False,
            "stream_responses": True,
        },
        description="User preferences"
    )


class UserUpdateSchema(BaseModel):
    """Schema for updating a user."""
    name: Optional[str] = Field(None, max_length=255)
    email: Optional[str] = Field(None, max_length=255)
    preferences: Optional[Dict[str, Any]] = None


class UserPreferencesSchema(BaseModel):
    """Schema for user preferences."""
    default_template: str = "basic"
    default_language: str = "en"
    auto_approve: bool = False
    stream_responses: bool = True
    show_confidence_scores: bool = True


class UserStatsSchema(BaseModel):
    """Schema for user statistics."""
    total_generations: int = 0
    resume_count: int = 0
    cover_letter_count: int = 0
    ats_reports_count: int = 0
    average_ats_score: float = 0.0
    member_since: Optional[datetime] = None
    last_active: Optional[datetime] = None


class UserSchema(BaseModel):
    """Schema for user profile response."""
    id: str
    email: Optional[str] = None
    name: Optional[str] = None
    preferences: Dict[str, Any] = Field(default_factory=dict)
    stats: Optional[UserStatsSchema] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class UserDeleteSchema(BaseModel):
    """Schema for user deletion confirmation."""
    user_id: str
    deleted_resumes: int = 0
    deleted_cover_letters: int = 0
    deleted_ats_reports: int = 0
    deleted_at: datetime = Field(default_factory=datetime.utcnow)