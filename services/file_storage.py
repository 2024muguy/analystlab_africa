"""
CV Architect Pro - File Storage Service
Upload resumes to Cloudinary for persistent storage.
"""

import cloudinary
import cloudinary.uploader
import cloudinary.api
import os
import logging
from typing import Optional, Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

# ============================================================================
# CLOUDINARY CONFIGURATION
# ============================================================================

CLOUD_NAME = os.getenv("CLOUDINARY_CLOUD_NAME")
API_KEY = os.getenv("CLOUDINARY_API_KEY")
API_SECRET = os.getenv("CLOUDINARY_API_SECRET")

# Check if configured
IS_CONFIGURED = all([CLOUD_NAME, API_KEY, API_SECRET])

if IS_CONFIGURED:
    cloudinary.config(
        cloud_name=CLOUD_NAME,
        api_key=API_KEY,
        api_secret=API_SECRET,
        secure=True,
    )
    logger.info("Cloudinary configured successfully")
else:
    logger.warning("Cloudinary not configured. File storage will use local fallback.")


# ============================================================================
# UPLOAD FUNCTIONS
# ============================================================================

def upload_resume_file(
    file_content: bytes,
    filename: str,
    user_id: str,
    folder: str = "resumes",
) -> dict:
    """
    Upload resume file to Cloudinary.
    
    Args:
        file_content: File bytes
        filename: Original filename
        user_id: User identifier for folder structure
        folder: Base folder (default: "resumes")
    
    Returns:
        Dict with URL, public_id, and size
    """
    if not IS_CONFIGURED:
        return _fallback_local_storage(file_content, filename, user_id)
    
    try:
        # Remove file extension for public_id
        name_without_ext = os.path.splitext(filename)[0]
        
        result = cloudinary.uploader.upload(
            file_content,
            public_id=f"{folder}/{user_id}/{name_without_ext}",
            resource_type="raw",
            overwrite=True,
            unique_filename=True,
            use_filename=True,
        )
        
        logger.info(f"Uploaded {filename} to Cloudinary as {result['public_id']}")
        
        return {
            "url": result["secure_url"],
            "public_id": result["public_id"],
            "size": result["bytes"],
            "format": result.get("format", ""),
            "created_at": result.get("created_at", ""),
            "provider": "cloudinary",
        }
        
    except Exception as e:
        logger.error(f"Cloudinary upload failed: {e}")
        return _fallback_local_storage(file_content, filename, user_id)


def upload_generated_resume(
    resume_text: str,
    user_id: str,
    filename: str = "generated_resume.txt",
) -> dict:
    """
    Upload generated resume text to Cloudinary.
    """
    file_content = resume_text.encode('utf-8')
    return upload_resume_file(file_content, filename, user_id, folder="generated")


def delete_resume_file(public_id: str) -> bool:
    """
    Delete file from Cloudinary.
    """
    if not IS_CONFIGURED:
        logger.warning("Cloudinary not configured. Cannot delete remote file.")
        return False
    
    try:
        result = cloudinary.uploader.destroy(public_id, resource_type="raw")
        success = result.get("result") == "ok"
        
        if success:
            logger.info(f"Deleted Cloudinary file: {public_id}")
        else:
            logger.warning(f"Failed to delete {public_id}: {result}")
        
        return success
        
    except Exception as e:
        logger.error(f"Cloudinary delete failed: {e}")
        return False


def get_file_url(public_id: str) -> Optional[str]:
    """
    Get public URL for a Cloudinary file.
    """
    if not IS_CONFIGURED:
        return None
    
    try:
        return cloudinary.utils.cloudinary_url(
            public_id,
            resource_type="raw",
        )[0]
    except Exception as e:
        logger.error(f"Failed to get URL: {e}")
        return None


def list_user_files(user_id: str, folder: str = "resumes") -> list:
    """
    List all files for a user.
    """
    if not IS_CONFIGURED:
        return []
    
    try:
        result = cloudinary.api.resources(
            type="upload",
            prefix=f"{folder}/{user_id}/",
            resource_type="raw",
        )
        return result.get("resources", [])
    except Exception as e:
        logger.error(f"Failed to list files: {e}")
        return []


def get_storage_usage() -> dict:
    """
    Get Cloudinary storage usage stats.
    """
    if not IS_CONFIGURED:
        return {"configured": False}
    
    try:
        result = cloudinary.api.usage()
        return {
            "configured": True,
            "plan": result.get("plan", ""),
            "used_bytes": result.get("storage", {}).get("usage", 0),
            "limit_bytes": result.get("storage", {}).get("limit", 0),
            "used_percent": result.get("storage", {}).get("used_percent", 0),
            "transformations_used": result.get("transformations", {}).get("usage", 0),
        }
    except Exception as e:
        logger.error(f"Failed to get usage: {e}")
        return {"configured": True, "error": str(e)}


# ============================================================================
# FALLBACK LOCAL STORAGE
# ============================================================================

def _fallback_local_storage(file_content: bytes, filename: str, user_id: str) -> dict:
    """
    Store file locally when Cloudinary is not configured.
    """
    import tempfile
    
    local_dir = os.path.join(tempfile.gettempdir(), "cv_architect_pro", user_id)
    os.makedirs(local_dir, exist_ok=True)
    
    filepath = os.path.join(local_dir, filename)
    
    with open(filepath, 'wb') as f:
        f.write(file_content)
    
    logger.info(f"Stored file locally: {filepath}")
    
    return {
        "url": filepath,
        "public_id": f"local/{user_id}/{filename}",
        "size": len(file_content),
        "provider": "local_fallback",
    }