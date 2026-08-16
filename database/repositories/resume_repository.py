"""
CV Architect Pro - Resume Repository
Data access layer for resumes.
"""

import logging
from typing import Optional, List
from sqlalchemy.orm import Session

from database.models import Resume

logger = logging.getLogger(__name__)


class ResumeRepository:
    """Repository for Resume model operations."""
    
    def __init__(self, session: Session):
        """Initialize with database session."""
        self.session = session
    
    def create(
        self,
        user_id: str,
        content: str,
        title: Optional[str] = None,
        domain: Optional[str] = None,
        template: Optional[str] = None,
        ats_score: Optional[float] = None,
    ) -> Resume:
        """Create a new resume."""
        resume = Resume(
            user_id=user_id,
            content=content,
            title=title,
            domain=domain,
            template=template,
            ats_score=ats_score,
            word_count=len(content.split()),
        )
        self.session.add(resume)
        self.session.flush()
        logger.info(f"Created resume: {resume.id}")
        return resume
    
    def get_by_id(self, resume_id: str) -> Optional[Resume]:
        """Get resume by ID."""
        return self.session.query(Resume).filter(Resume.id == resume_id).first()
    
    def get_by_user(self, user_id: str, limit: int = 10) -> List[Resume]:
        """Get resumes for a user."""
        return (
            self.session.query(Resume)
            .filter(Resume.user_id == user_id)
            .order_by(Resume.created_at.desc())
            .limit(limit)
            .all()
        )
    
    def update(self, resume_id: str, **kwargs) -> bool:
        """Update resume fields."""
        resume = self.get_by_id(resume_id)
        if resume:
            for key, value in kwargs.items():
                if hasattr(resume, key):
                    setattr(resume, key, value)
            self.session.flush()
            return True
        return False
    
    def delete(self, resume_id: str) -> bool:
        """Delete a resume."""
        resume = self.get_by_id(resume_id)
        if resume:
            self.session.delete(resume)
            self.session.flush()
            return True
        return False