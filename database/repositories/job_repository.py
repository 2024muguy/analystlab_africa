"""
CV Architect Pro - Job Repository
Data access layer for job descriptions.
"""

import logging
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session

from database.models import JobDescription

logger = logging.getLogger(__name__)


class JobRepository:
    """Repository for JobDescription model operations."""
    
    def __init__(self, session: Session):
        """Initialize with database session."""
        self.session = session
    
    def create(
        self,
        user_id: str,
        content: str,
        title: Optional[str] = None,
        company: Optional[str] = None,
        extracted_keywords: Optional[Dict[str, Any]] = None,
    ) -> JobDescription:
        """Create a new job description."""
        job = JobDescription(
            user_id=user_id,
            content=content,
            title=title,
            company=company,
            extracted_keywords=extracted_keywords or {},
        )
        self.session.add(job)
        self.session.flush()
        logger.info(f"Created job description: {job.id} ({title or 'Untitled'})")
        return job
    
    def get_by_id(self, job_id: str) -> Optional[JobDescription]:
        """Get job description by ID."""
        return (
            self.session.query(JobDescription)
            .filter(JobDescription.id == job_id)
            .first()
        )
    
    def get_by_user(
        self, user_id: str, limit: int = 20
    ) -> List[JobDescription]:
        """Get job descriptions for a user."""
        return (
            self.session.query(JobDescription)
            .filter(JobDescription.user_id == user_id)
            .order_by(JobDescription.created_at.desc())
            .limit(limit)
            .all()
        )
    
    def search_by_title(
        self, user_id: str, title_query: str
    ) -> List[JobDescription]:
        """Search jobs by title."""
        return (
            self.session.query(JobDescription)
            .filter(
                JobDescription.user_id == user_id,
                JobDescription.title.ilike(f"%{title_query}%")
            )
            .order_by(JobDescription.created_at.desc())
            .all()
        )
    
    def search_by_company(
        self, user_id: str, company_query: str
    ) -> List[JobDescription]:
        """Search jobs by company."""
        return (
            self.session.query(JobDescription)
            .filter(
                JobDescription.user_id == user_id,
                JobDescription.company.ilike(f"%{company_query}%")
            )
            .order_by(JobDescription.created_at.desc())
            .all()
        )
    
    def get_unique_companies(self, user_id: str) -> List[str]:
        """Get list of unique companies for a user."""
        from sqlalchemy import distinct
        result = (
            self.session.query(distinct(JobDescription.company))
            .filter(
                JobDescription.user_id == user_id,
                JobDescription.company.isnot(None)
            )
            .all()
        )
        return [r[0] for r in result if r[0]]
    
    def update(self, job_id: str, **kwargs) -> bool:
        """Update job description fields."""
        job = self.get_by_id(job_id)
        if job:
            for key, value in kwargs.items():
                if hasattr(job, key):
                    setattr(job, key, value)
            self.session.flush()
            return True
        return False
    
    def count_by_user(self, user_id: str) -> int:
        """Count job descriptions for a user."""
        return (
            self.session.query(JobDescription)
            .filter(JobDescription.user_id == user_id)
            .count()
        )
    
    def delete(self, job_id: str) -> bool:
        """Delete a job description."""
        job = self.get_by_id(job_id)
        if job:
            self.session.delete(job)
            self.session.flush()
            logger.info(f"Deleted job description: {job_id}")
            return True
        return False