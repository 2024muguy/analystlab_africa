"""
CV Architect Pro - Resume Builder Route
API endpoints for resume upload, optimization, and export with auth/cooldowns.
"""

from fastapi import APIRouter, HTTPException, UploadFile, File, Depends
from pydantic import BaseModel, Field
from typing import Optional, List
import os
import tempfile
import logging

from auth.dependencies import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter()


class ResumeOptimizeRequest(BaseModel):
    resume_text: str = Field(..., min_length=10)
    job_description: Optional[str] = None
    template: str = "basic"
    auto_approve: bool = False
    language: str = "en"


class KeywordExtractRequest(BaseModel):
    job_description: str = Field(..., min_length=10)


class LinkedInImportURLRequest(BaseModel):
    url: str


class LinkedInImportDictRequest(BaseModel):
    data: dict


@router.post("/optimize")
async def optimize_resume(
    request: ResumeOptimizeRequest,
    user: dict = Depends(get_current_user),
):
    """
    Optimize a resume with:
    - Authentication required
    - Template access check
    - Cooldown enforcement
    - Rate limiting per tier
    """
    from app import get_subscription_service, get_cooldown_service, get_pipeline
    
    user_id = user["user_id"]
    subscription_service = get_subscription_service()
    cooldown_service = get_cooldown_service()
    
    # Check cooldown
    access = cooldown_service.check_and_enforce(user_id, "resume_optimizations")
    
    if not access["allowed"]:
        raise HTTPException(
            status_code=429,
            detail={
                "message": "Resume optimization limit reached. Please upgrade or wait.",
                "remaining_cooldown": access["remaining"],
                "tier": access["tier"],
            }
        )
    
    # Check template access
    if not subscription_service.has_template_access(user_id, request.template):
        raise HTTPException(
            status_code=403,
            detail={
                "message": f"Template '{request.template}' is not available on your current plan.",
                "upgrade_url": "/api/subscription/plans",
            }
        )
    
    try:
        pipeline = get_pipeline()
        context = pipeline.process(
            resume_text=request.resume_text,
            job_description=request.job_description,
            template=request.template,
            auto_approve=request.auto_approve,
        )
        
        # Increment usage
        subscription_service.increment_usage(user_id, "resume_optimizations")
        
        # Get remaining quota
        summary = subscription_service.get_usage_summary(user_id)
        limit = summary["limits"].get("resume_optimizations", 0)
        used = summary["usage"].get("resume_optimizations", 0)
        
        return {
            "success": True,
            "optimized_resume": context.formatted_output or context.optimized_content,
            "ats_score": context.ats_score,
            "detected_domain": context.detected_domain,
            "domain_confidence": context.domain_confidence,
            "suggestions": context.optimization_suggestions,
            "usage_remaining": None if limit == -1 else max(0, limit - used),
        }
    except Exception as e:
        logger.error(f"Resume optimization failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/extract-keywords")
async def extract_keywords(
    request: KeywordExtractRequest,
    user: dict = Depends(get_current_user),
):
    """Extract keywords from job description (authenticated)."""
    try:
        from mcp_servers.stateless.keyword_extractor import KeywordExtractionServer
        result = KeywordExtractionServer.extract(request.job_description)
        
        return {
            "success": True,
            "technical_skills": [{"skill": s[0], "confidence": s[1]} for s in result.technical_skills],
            "soft_skills": [{"skill": s[0], "confidence": s[1]} for s in result.soft_skills],
            "certifications": result.certifications,
            "experience_requirements": result.experience_requirements,
            "education_requirements": result.education_requirements,
            "total_keywords": result.total_keywords,
        }
    except Exception as e:
        logger.error(f"Keyword extraction failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/upload")
async def upload_resume(
    file: UploadFile = File(...),
    user: dict = Depends(get_current_user),
):
    """Upload and parse a resume file (authenticated)."""
    from app import get_subscription_service, get_cooldown_service
    
    user_id = user["user_id"]
    subscription_service = get_subscription_service()
    cooldown_service = get_cooldown_service()
    
    # Check cooldown for uploads
    access = cooldown_service.check_and_enforce(user_id, "file_upload")
    
    if not access["allowed"]:
        raise HTTPException(
            status_code=429,
            detail={
                "message": "Upload limit reached. Please wait or upgrade.",
                "remaining_cooldown": access["remaining"],
            }
        )
    
    # Check file size limit for tier
    summary = subscription_service.get_usage_summary(user_id)
    max_mb = summary["limits"].get("max_file_upload_mb", 5)
    
    content = await file.read()
    file_size_mb = len(content) / (1024 * 1024)
    
    if file_size_mb > max_mb:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Max size for your plan: {max_mb}MB"
        )
    
    try:
        from mcp_servers.stateless.pdf_parser import PDFParserServer
        
        temp_dir = tempfile.mkdtemp()
        temp_path = os.path.join(temp_dir, file.filename)
        
        with open(temp_path, 'wb') as f:
            f.write(content)
        
        result = PDFParserServer.parse(temp_path)
        
        os.remove(temp_path)
        os.rmdir(temp_dir)
        
        if not result.success:
            raise HTTPException(status_code=400, detail=result.error)
        
        return {
            "success": True,
            "text": result.text,
            "metadata": result.metadata,
            "file_size_mb": round(file_size_mb, 2),
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Resume upload failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/linkedin/import-url")
async def import_linkedin_url(
    request: LinkedInImportURLRequest,
    user: dict = Depends(get_current_user),
):
    """Import LinkedIn profile from URL (authenticated with tier check)."""
    from app import get_subscription_service, get_cooldown_service
    
    user_id = user["user_id"]
    subscription_service = get_subscription_service()
    cooldown_service = get_cooldown_service()
    
    # Check if LinkedIn import is available on this tier
    summary = subscription_service.get_usage_summary(user_id)
    if not summary["features"].get("linkedin_import", False):
        raise HTTPException(
            status_code=403,
            detail={
                "message": "LinkedIn import is not available on your current plan.",
                "upgrade_url": "/api/subscription/plans",
            }
        )
    
    # Check cooldown
    access = cooldown_service.check_and_enforce(user_id, "linkedin_imports")
    
    if not access["allowed"]:
        raise HTTPException(
            status_code=429,
            detail={
                "message": "LinkedIn import limit reached. Please upgrade or wait.",
                "remaining_cooldown": access["remaining"],
            }
        )
    
    try:
        from mcp_servers.stateless.linkedin_parser import LinkedInParserServer
        profile = LinkedInParserServer.parse(request.url)
        
        if not profile.name:
            raise HTTPException(status_code=400, detail="Could not fetch LinkedIn profile")
        
        resume_text = LinkedInParserServer.profile_to_resume_text(profile)
        
        # Increment usage
        subscription_service.increment_usage(user_id, "linkedin_imports")
        
        return {
            "success": True,
            "profile": {
                "name": profile.name,
                "headline": profile.headline,
                "location": profile.location,
                "about": profile.about,
                "experience_count": len(profile.experience),
                "education_count": len(profile.education),
                "skills_count": len(profile.skills),
            },
            "resume_text": resume_text,
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"LinkedIn import failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/linkedin/import-dict")
async def import_linkedin_dict(
    request: LinkedInImportDictRequest,
    user: dict = Depends(get_current_user),
):
    """Import LinkedIn profile from structured dictionary (authenticated)."""
    from app import get_subscription_service, get_cooldown_service
    
    user_id = user["user_id"]
    subscription_service = get_subscription_service()
    cooldown_service = get_cooldown_service()
    
    # Check tier access
    summary = subscription_service.get_usage_summary(user_id)
    if not summary["features"].get("linkedin_import", False):
        raise HTTPException(
            status_code=403,
            detail="LinkedIn import not available on your plan. Upgrade to Pro or Premium."
        )
    
    try:
        from mcp_servers.stateless.linkedin_parser import LinkedInParserServer
        profile = LinkedInParserServer.parse(request.data)
        resume_text = LinkedInParserServer.profile_to_resume_text(profile)
        
        subscription_service.increment_usage(user_id, "linkedin_imports")
        
        return {
            "success": True,
            "resume_text": resume_text,
        }
    except Exception as e:
        logger.error(f"LinkedIn dict import failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/templates")
async def get_templates(user: dict = Depends(get_current_user)):
    """
    Get available CV templates for the user's subscription tier.
    Free users only see 'basic'. Premium/Admin see all 5.
    """
    from app import get_subscription_service
    
    user_id = user["user_id"]
    subscription_service = get_subscription_service()
    
    tier = subscription_service.get_tier(user_id)
    available_templates = subscription_service.get_tier_features(user_id).get("templates", [])
    
    # Get all templates
    from agents.workflow_templates import WorkflowTemplates
    all_templates = WorkflowTemplates.list_templates()
    
    # Mark which templates are available vs locked
    for template in all_templates:
        template["available"] = template["id"] in available_templates or tier == "admin"
        template["locked_reason"] = (
            None if template["available"] else
            f"Requires Premium plan (your tier: {tier})"
        )
    
    return {
        "templates": all_templates,
        "tier": tier,
        "available_templates": available_templates,
    }


@router.get("/quota")
async def get_resume_quota(user: dict = Depends(get_current_user)):
    """Get resume optimization quota for current user."""
    from app import get_subscription_service, get_cooldown_service
    
    user_id = user["user_id"]
    subscription_service = get_subscription_service()
    cooldown_service = get_cooldown_service()
    
    summary = subscription_service.get_usage_summary(user_id)
    limit = summary["limits"].get("resume_optimizations", 0)
    used = summary["usage"].get("resume_optimizations", 0)
    
    return {
        "tier": summary["tier"],
        "limit": limit,
        "used": used,
        "remaining": None if limit == -1 else max(0, limit - used),
        "is_unlimited": limit == -1,
        "cooldown_status": cooldown_service.get_cooldown_status(user_id),
    }