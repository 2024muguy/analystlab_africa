"""
CV Architect Pro - Database Models
SQLAlchemy ORM models for Neon DB.
"""

import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, Float, Boolean, Text,
    DateTime, ForeignKey, JSON, Enum as SAEnum
)
from sqlalchemy.orm import relationship
import enum

from .base import Base


def generate_uuid():
    """Generate a unique identifier."""
    return str(uuid.uuid4())


class User(Base):
    """User profile model."""
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    email = Column(String(255), unique=True, nullable=True)
    name = Column(String(255), nullable=True)
    preferences = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    resumes = relationship("Resume", back_populates="user")
    cover_letters = relationship("CoverLetter", back_populates="user")
    ats_reports = relationship("ATSReport", back_populates="user")


class Resume(Base):
    """Resume model."""
    __tablename__ = "resumes"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    title = Column(String(255), nullable=True)
    content = Column(Text, nullable=False)
    original_content = Column(Text, nullable=True)
    domain = Column(String(100), nullable=True)
    template = Column(String(50), nullable=True)
    ats_score = Column(Float, nullable=True)
    word_count = Column(Integer, nullable=True)
    is_current = Column(Boolean, default=False)
    metadata_json = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="resumes")
    versions = relationship("ResumeVersion", back_populates="resume")
    cover_letters = relationship("CoverLetter", back_populates="resume")


class ResumeVersion(Base):
    """Resume version history model."""
    __tablename__ = "resume_versions"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    resume_id = Column(String, ForeignKey("resumes.id"), nullable=False)
    version_number = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    domain = Column(String(100), nullable=True)
    template = Column(String(50), nullable=True)
    ats_score = Column(Float, nullable=True)
    word_count = Column(Integer, nullable=True)
    change_description = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    resume = relationship("Resume", back_populates="versions")


class CoverLetter(Base):
    """Cover letter model."""
    __tablename__ = "cover_letters"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    resume_id = Column(String, ForeignKey("resumes.id"), nullable=True)
    job_description = Column(Text, nullable=True)
    content = Column(Text, nullable=False)
    tone = Column(String(50), nullable=True)
    domain = Column(String(100), nullable=True)
    confidence_score = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="cover_letters")
    resume = relationship("Resume", back_populates="cover_letters")


class JobDescription(Base):
    """Job description model."""
    __tablename__ = "job_descriptions"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    title = Column(String(255), nullable=True)
    company = Column(String(255), nullable=True)
    content = Column(Text, nullable=False)
    extracted_keywords = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)


class ATSReport(Base):
    """ATS scoring report model."""
    __tablename__ = "ats_reports"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    resume_id = Column(String, ForeignKey("resumes.id"), nullable=True)
    job_description_id = Column(String, ForeignKey("job_descriptions.id"), nullable=True)
    overall_score = Column(Float, nullable=False)
    breakdown = Column(JSON, default=dict)
    matched_keywords = Column(JSON, default=list)
    missing_keywords = Column(JSON, default=list)
    suggestions = Column(JSON, default=list)
    estimated_ranking = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="ats_reports")


class Skill(Base):
    """Skills database model."""
    __tablename__ = "skills"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    name = Column(String(255), unique=True, nullable=False)
    category = Column(String(100), nullable=True)
    domain = Column(String(100), nullable=True)
    is_technical = Column(Boolean, default=True)
    popularity_score = Column(Float, default=0.0)