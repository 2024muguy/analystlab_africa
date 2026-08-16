"""
CV Architect Pro - Cover Letter Repository
Data access layer for cover letters.
"""

import logging
from typing import Optional, List
from sqlalchemy.orm import Session

from database.models import CoverLetter

logger = logging.getLogger(__name__)


class CoverLetterRepository:
    """Repository for CoverLetter model operations."""
    
    def __init__(self, session: Session):
        """Initialize with database session."""
        self.session = session
    
    def create(
        self,
        user_id: str,
        content: str,
        resume_id: Optional[str] = None,
        job_description: Optional[str] = None,
        tone: Optional[str] = None,
        domain: Optional[str] = None,
        confidence_score: Optional[float] = None,
    ) -> CoverLetter:
        """Create a new cover letter."""
        cover_letter = CoverLetter(
            user_id=user_id,
            resume_id=resume_id,
            job_description=job_description,
            content=content,
            tone=tone,
            domain=domain,
            confidence_score=confidence_score,
        )
        self.session.add(cover_letter)
        self.session.flush()
        logger.info(f"Created cover letter: {cover_letter.id}")
        return cover_letter
    
    def get_by_id(self, letter_id: str) -> Optional[CoverLetter]:
        """Get cover letter by ID."""
        return (
            self.session.query(CoverLetter)
            .filter(CoverLetter.id == letter_id)
            .first()
        )
    
    def get_by_user(
        self, user_id: str, limit: int = 10
    ) -> List[CoverLetter]:
        """Get cover letters for a user."""
        return (
            self.session.query(CoverLetter)
            .filter(CoverLetter.user_id == user_id)
            .order_by(CoverLetter.created_at.desc())
            .limit(limit)
            .all()
        )
    
    def get_by_resume(self, resume_id: str) -> List[CoverLetter]:
        """Get cover letters generated for a specific resume."""
        return (
            self.session.query(CoverLetter)
            .filter(CoverLetter.resume_id == resume_id)
            .order_by(CoverLetter.created_at.desc())
            .all()
        )
    
    def get_latest(self, user_id: str) -> Optional[CoverLetter]:
        """Get the most recent cover letter for a user."""
        return (
            self.session.query(CoverLetter)
            .filter(CoverLetter.user_id == user_id)
            .order_by(CoverLetter.created_at.desc())
            .first()
        )
    
    def update(self, letter_id: str, **kwargs) -> bool:
        """Update cover letter fields."""
        cover_letter = self.get_by_id(letter_id)
        if cover_letter:
            for key, value in kwargs.items():
                if hasattr(cover_letter, key):
                    setattr(cover_letter, key, value)
            self.session.flush()
            return True
        return False
    
    def count_by_user(self, user_id: str) -> int:
        """Count cover letters for a user."""
        return (
            self.session.query(CoverLetter)
            .filter(CoverLetter.user_id == user_id)
            .count()
        )
    
    def delete(self, letter_id: str) -> bool:
        """Delete a cover letter."""
        cover_letter = self.get_by_id(letter_id)
        if cover_letter:
            self.session.delete(cover_letter)
            self.session.flush()
            logger.info(f"Deleted cover letter: {letter_id}")
            return True
        return False