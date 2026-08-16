"""
CV Architect Pro - ATS Repository
Data access layer for ATS scoring reports.
"""

import logging
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime

from database.models import ATSReport

logger = logging.getLogger(__name__)


class ATSRepository:
    """Repository for ATSReport model operations."""
    
    def __init__(self, session: Session):
        """Initialize with database session."""
        self.session = session
    
    def create(
        self,
        user_id: str,
        overall_score: float,
        breakdown: Optional[Dict[str, Any]] = None,
        matched_keywords: Optional[List[str]] = None,
        missing_keywords: Optional[List[str]] = None,
        suggestions: Optional[List[str]] = None,
        estimated_ranking: Optional[str] = None,
        resume_id: Optional[str] = None,
        job_description_id: Optional[str] = None,
    ) -> ATSReport:
        """Create a new ATS report."""
        report = ATSReport(
            user_id=user_id,
            resume_id=resume_id,
            job_description_id=job_description_id,
            overall_score=overall_score,
            breakdown=breakdown or {},
            matched_keywords=matched_keywords or [],
            missing_keywords=missing_keywords or [],
            suggestions=suggestions or [],
            estimated_ranking=estimated_ranking,
        )
        self.session.add(report)
        self.session.flush()
        logger.info(f"Created ATS report: {report.id} (Score: {overall_score}%)")
        return report
    
    def get_by_id(self, report_id: str) -> Optional[ATSReport]:
        """Get ATS report by ID."""
        return self.session.query(ATSReport).filter(ATSReport.id == report_id).first()
    
    def get_by_user(
        self, user_id: str, limit: int = 20
    ) -> List[ATSReport]:
        """Get ATS reports for a user."""
        return (
            self.session.query(ATSReport)
            .filter(ATSReport.user_id == user_id)
            .order_by(ATSReport.created_at.desc())
            .limit(limit)
            .all()
        )
    
    def get_by_resume(self, resume_id: str) -> List[ATSReport]:
        """Get ATS reports for a specific resume."""
        return (
            self.session.query(ATSReport)
            .filter(ATSReport.resume_id == resume_id)
            .order_by(ATSReport.created_at.desc())
            .all()
        )
    
    def get_latest(self, user_id: str) -> Optional[ATSReport]:
        """Get the most recent ATS report for a user."""
        return (
            self.session.query(ATSReport)
            .filter(ATSReport.user_id == user_id)
            .order_by(ATSReport.created_at.desc())
            .first()
        )
    
    def get_average_score(self, user_id: str) -> float:
        """Get average ATS score for a user."""
        from sqlalchemy import func
        result = (
            self.session.query(func.avg(ATSReport.overall_score))
            .filter(ATSReport.user_id == user_id)
            .scalar()
        )
        return round(result, 1) if result else 0.0
    
    def get_score_trend(self, user_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get ATS score trend over time."""
        reports = (
            self.session.query(ATSReport)
            .filter(ATSReport.user_id == user_id)
            .order_by(ATSReport.created_at.asc())
            .limit(limit)
            .all()
        )
        
        return [
            {
                'date': r.created_at.isoformat(),
                'score': r.overall_score,
                'ranking': r.estimated_ranking,
            }
            for r in reports
        ]
    
    def delete(self, report_id: str) -> bool:
        """Delete an ATS report."""
        report = self.get_by_id(report_id)
        if report:
            self.session.delete(report)
            self.session.flush()
            logger.info(f"Deleted ATS report: {report_id}")
            return True
        return False
    
    def delete_by_user(self, user_id: str) -> int:
        """Delete all ATS reports for a user."""
        count = (
            self.session.query(ATSReport)
            .filter(ATSReport.user_id == user_id)
            .delete()
        )
        self.session.flush()
        logger.info(f"Deleted {count} ATS reports for user: {user_id}")
        return count