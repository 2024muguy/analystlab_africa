"""
CV Architect Pro - Persistent Version Service
Stores version history in Neon DB.
"""

from database.connection import get_session
from database.repositories.version_repository import VersionRepository
import logging

logger = logging.getLogger(__name__)


class PersistentVersionService:
    def __init__(self):
        pass
    
    def save_version(self, user_id: str, resume_content: str, metadata: dict) -> dict:
        session = get_session()
        try:
            repo = VersionRepository(session)
            version = repo.create(
                resume_id=metadata.get("resume_id", user_id),
                content=resume_content,
                version_number=metadata.get("version_number", 1),
                domain=metadata.get("domain"),
                template=metadata.get("template"),
                ats_score=metadata.get("ats_score"),
            )
            session.commit()
            return {"version_id": version.id, "success": True}
        finally:
            session.close()
    
    def list_versions(self, user_id: str) -> list:
        session = get_session()
        try:
            repo = VersionRepository(session)
            versions = repo.get_by_resume(user_id)
            return [{"id": v.id, "version_number": v.version_number, "ats_score": v.ats_score, "content": v.content} for v in versions]
        finally:
            session.close()
