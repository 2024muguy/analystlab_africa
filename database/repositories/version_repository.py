"""
CV Architect Pro - Version Repository
Data access layer for resume version history.
"""

import logging
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime

from database.models import ResumeVersion

logger = logging.getLogger(__name__)


class VersionRepository:
    """Repository for ResumeVersion model operations."""
    
    def __init__(self, session: Session):
        """Initialize with database session."""
        self.session = session
    
    def create(
        self,
        resume_id: str,
        content: str,
        version_number: int,
        domain: Optional[str] = None,
        template: Optional[str] = None,
        ats_score: Optional[float] = None,
        change_description: Optional[str] = None,
    ) -> ResumeVersion:
        """Create a new resume version."""
        version = ResumeVersion(
            resume_id=resume_id,
            content=content,
            version_number=version_number,
            domain=domain,
            template=template,
            ats_score=ats_score,
            word_count=len(content.split()),
            change_description=change_description,
        )
        self.session.add(version)
        self.session.flush()
        logger.info(f"Created resume version: {version.id} (v{version_number})")
        return version
    
    def get_by_id(self, version_id: str) -> Optional[ResumeVersion]:
        """Get version by ID."""
        return (
            self.session.query(ResumeVersion)
            .filter(ResumeVersion.id == version_id)
            .first()
        )
    
    def get_by_resume(
        self, resume_id: str
    ) -> List[ResumeVersion]:
        """Get all versions for a resume."""
        return (
            self.session.query(ResumeVersion)
            .filter(ResumeVersion.resume_id == resume_id)
            .order_by(ResumeVersion.version_number.desc())
            .all()
        )
    
    def get_latest(self, resume_id: str) -> Optional[ResumeVersion]:
        """Get the latest version of a resume."""
        return (
            self.session.query(ResumeVersion)
            .filter(ResumeVersion.resume_id == resume_id)
            .order_by(ResumeVersion.version_number.desc())
            .first()
        )
    
    def get_next_version_number(self, resume_id: str) -> int:
        """Get the next version number for a resume."""
        latest = self.get_latest(resume_id)
        return (latest.version_number + 1) if latest else 1
    
    def get_version_by_number(
        self, resume_id: str, version_number: int
    ) -> Optional[ResumeVersion]:
        """Get a specific version by number."""
        return (
            self.session.query(ResumeVersion)
            .filter(
                ResumeVersion.resume_id == resume_id,
                ResumeVersion.version_number == version_number,
            )
            .first()
        )
    
    def get_ats_trend(self, resume_id: str) -> List[Dict[str, Any]]:
        """Get ATS score trend across versions."""
        versions = (
            self.session.query(ResumeVersion)
            .filter(
                ResumeVersion.resume_id == resume_id,
                ResumeVersion.ats_score.isnot(None),
            )
            .order_by(ResumeVersion.version_number.asc())
            .all()
        )
        
        return [
            {
                'version': v.version_number,
                'score': v.ats_score,
                'word_count': v.word_count,
                'created_at': v.created_at.isoformat(),
            }
            for v in versions
        ]
    
    def compare_versions(
        self, version_id_1: str, version_id_2: str
    ) -> Optional[Dict[str, Any]]:
        """Compare two resume versions."""
        v1 = self.get_by_id(version_id_1)
        v2 = self.get_by_id(version_id_2)
        
        if not v1 or not v2:
            return None
        
        words1 = set(v1.content.lower().split())
        words2 = set(v2.content.lower().split())
        
        return {
            'version_1': {
                'id': v1.id,
                'number': v1.version_number,
                'word_count': v1.word_count,
                'ats_score': v1.ats_score,
                'created_at': v1.created_at.isoformat(),
            },
            'version_2': {
                'id': v2.id,
                'number': v2.version_number,
                'word_count': v2.word_count,
                'ats_score': v2.ats_score,
                'created_at': v2.created_at.isoformat(),
            },
            'differences': {
                'word_count_delta': v2.word_count - v1.word_count,
                'ats_score_delta': (
                    round(v2.ats_score - v1.ats_score, 1)
                    if v1.ats_score and v2.ats_score else None
                ),
                'words_added': list(words2 - words1)[:50],
                'words_removed': list(words1 - words2)[:50],
                'words_common': len(words1 & words2),
            },
        }
    
    def count_versions(self, resume_id: str) -> int:
        """Count versions for a resume."""
        return (
            self.session.query(ResumeVersion)
            .filter(ResumeVersion.resume_id == resume_id)
            .count()
        )
    
    def delete_version(self, version_id: str) -> bool:
        """Delete a specific version."""
        version = self.get_by_id(version_id)
        if version:
            self.session.delete(version)
            self.session.flush()
            logger.info(f"Deleted version: {version_id}")
            return True
        return False
    
    def delete_old_versions(self, resume_id: str, keep_last: int = 10) -> int:
        """Delete old versions, keeping only the most recent ones."""
        versions = self.get_by_resume(resume_id)
        
        if len(versions) <= keep_last:
            return 0
        
        # Keep most recent, delete older ones
        to_delete = versions[keep_last:]
        count = 0
        
        for version in to_delete:
            self.session.delete(version)
            count += 1
        
        self.session.flush()
        logger.info(f"Deleted {count} old versions for resume: {resume_id}")
        return count