"""
CV Architect Pro - Storage Routes
Endpoints for Cloudinary file management.
"""

from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from pydantic import BaseModel
from typing import Optional
import logging

from auth.dependencies import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter()


class DeleteFileRequest(BaseModel):
    public_id: str


class SyncAllRequest(BaseModel):
    user_id: str


@router.get("/usage")
async def get_storage_usage(user: dict = Depends(get_current_user)):
    """Get Cloudinary storage usage."""
    from services.file_storage import get_storage_usage
    return get_storage_usage()


@router.get("/files/{user_id}")
async def list_files(user_id: str, user: dict = Depends(get_current_user)):
    """List all files for a user."""
    from services.file_storage import list_user_files
    files = list_user_files(user_id)
    return {"files": files}


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    user_id: str = Form(...),
    user: dict = Depends(get_current_user),
):
    """Upload a file to Cloudinary."""
    from services.file_storage import upload_resume_file
    
    content = await file.read()
    result = upload_resume_file(content, file.filename, user_id)
    return result


@router.post("/delete")
async def delete_file(
    request: DeleteFileRequest,
    user: dict = Depends(get_current_user),
):
    """Delete a file from Cloudinary."""
    from services.file_storage import delete_resume_file
    
    success = delete_resume_file(request.public_id)
    if not success:
        raise HTTPException(status_code=400, detail="Delete failed")
    return {"success": True}


@router.post("/sync-all")
async def sync_all(
    request: SyncAllRequest,
    user: dict = Depends(get_current_user),
):
    """
    Sync all user's resumes from DB to Cloudinary.
    Fetches all version history and uploads to cloud.
    """
    from services.version_service import VersionService
    from services.file_storage import upload_generated_resume
    
    version_service = VersionService()
    versions = version_service.get_versions(request.user_id)
    
    synced = 0
    for i, version in enumerate(versions):
        content = version.get("content", "")
        if content:
            filename = f"resume_v{version.get('version_number', i + 1)}.txt"
            upload_generated_resume(content, request.user_id, filename)
            synced += 1
    
    return {"success": True, "synced_count": synced}