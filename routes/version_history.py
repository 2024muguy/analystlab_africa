"""
CV Architect Pro - Version History Route
API endpoints for resume version management.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


class VersionSaveRequest(BaseModel):
    user_id: str
    resume_content: str
    metadata: Dict[str, Any]


class VersionCompareRequest(BaseModel):
    version_id_1: str
    version_id_2: str


class VersionRestoreRequest(BaseModel):
    version_id: str
    user_id: str


@router.post("/save")
async def save_version(request: VersionSaveRequest):
    """Save a resume version."""
    try:
        from app import get_version_service
        service = get_version_service()
        return service.save_version(
            user_id=request.user_id,
            resume_content=request.resume_content,
            metadata=request.metadata,
        )
    except Exception as e:
        logger.error(f"Save version failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/list/{user_id}")
async def list_versions(user_id: str):
    """Get version history for a user."""
    try:
        from app import get_version_service
        service = get_version_service()
        versions = service.get_versions(user_id)
        return {"versions": versions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/compare")
async def compare_versions(request: VersionCompareRequest):
    """Compare two versions."""
    try:
        from app import get_version_service
        service = get_version_service()
        return service.compare_versions(request.version_id_1, request.version_id_2)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/restore")
async def restore_version(request: VersionRestoreRequest):
    """Restore a version."""
    try:
        from app import get_version_service
        service = get_version_service()
        result = service.restore_version(request.version_id, request.user_id)
        return {"success": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))