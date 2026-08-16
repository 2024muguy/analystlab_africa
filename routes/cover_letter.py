"""
CV Architect Pro - Cover Letter Route
API endpoints for cover letter generation with cooldown enforcement.
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Optional
import logging

from auth.dependencies import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter()


class CoverLetterRequest(BaseModel):
    resume_text: str = Field(..., min_length=10)
    job_description: str = Field(..., min_length=10)
    tone: str = "Professional"
    force_domain: Optional[str] = None
    language: str = "en"


class CoverLetterResponse(BaseModel):
    success: bool
    content: str
    domain_used: Optional[str] = None
    confidence: Optional[float] = None
    tone: Optional[str] = None
    generated_at: Optional[str] = None
    error: Optional[str] = None
    usage_remaining: Optional[int] = None
    cooldown_remaining: Optional[dict] = None


@router.post("/generate", response_model=CoverLetterResponse)
async def generate_cover_letter(
    request: CoverLetterRequest,
    user: dict = Depends(get_current_user),
):
    """
    Generate a cover letter with:
    - Authentication required
    - Cooldown enforcement
    - Rate limiting per subscription tier
    - Usage tracking
    """
    from app import (
        get_cover_letter_service,
        get_subscription_service,
        get_cooldown_service,
    )
    
    user_id = user["user_id"]
    subscription_service = get_subscription_service()
    cooldown_service = get_cooldown_service()
    
    # ========================================================================
    # STEP 1: Check cooldown and rate limits
    # ========================================================================
    access = cooldown_service.check_and_enforce(user_id, "cover_letters")
    
    if not access["allowed"]:
        if access["reason"] == "cooldown":
            raise HTTPException(
                status_code=429,
                detail={
                    "message": "You've reached your monthly cover letter limit. Please upgrade your plan or wait for the reset.",
                    "remaining_cooldown": access["remaining"],
                    "tier": access["tier"],
                    "upgrade_url": "/api/subscription/plans",
                }
            )
        elif access["reason"] == "limit_exceeded":
            raise HTTPException(
                status_code=429,
                detail={
                    "message": "Cover letter limit exceeded. Cooldown has started.",
                    "remaining_cooldown": access["remaining"],
                    "tier": access["tier"],
                }
            )
    
    # ========================================================================
    # STEP 2: Check template access (if using premium templates)
    # ========================================================================
    tier = subscription_service.get_tier(user_id)
    
    # ========================================================================
    # STEP 3: Generate the cover letter
    # ========================================================================
    try:
        service = get_cover_letter_service()
        result = service.generate(
            resume_text=request.resume_text,
            job_description=request.job_description,
            tone=request.tone,
            force_domain=request.force_domain,
        )
        
        # Ensure error is always present when success is False
        if not result.get('success') and not result.get('error'):
            result['error'] = "Generation failed - check server logs for details"
        
        # ====================================================================
        # STEP 4: Increment usage after successful generation
        # ====================================================================
        if result.get('success'):
            subscription_service.increment_usage(user_id, "cover_letters")
            
            # Get updated usage info
            usage_summary = subscription_service.get_usage_summary(user_id)
            remaining = usage_summary["limits"].get("cover_letters", 0)
            used = usage_summary["usage"].get("cover_letters", 0)
            
            result['usage_remaining'] = (
                None if remaining == -1 else max(0, remaining - used)
            )
        
        return result
        
    except Exception as e:
        logger.error(f"Cover letter generation failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/quota")
async def get_cover_letter_quota(user: dict = Depends(get_current_user)):
    """
    Get cover letter quota information for current user.
    """
    from app import get_subscription_service, get_cooldown_service
    
    user_id = user["user_id"]
    subscription_service = get_subscription_service()
    cooldown_service = get_cooldown_service()
    
    usage_summary = subscription_service.get_usage_summary(user_id)
    
    limit = usage_summary["limits"].get("cover_letters", 0)
    used = usage_summary["usage"].get("cover_letters", 0)
    
    return {
        "action": "cover_letters",
        "tier": usage_summary["tier"],
        "limit": limit,
        "used": used,
        "remaining": None if limit == -1 else max(0, limit - used),
        "is_unlimited": limit == -1,
        "cooldown_status": cooldown_service.get_cooldown_status(user_id),
    }


@router.get("/history")
async def get_cover_letter_history(user: dict = Depends(get_current_user)):
    """
    Get user's cover letter generation history.
    (In production, fetch from database)
    """
    # Placeholder - connect to database in production
    return {
        "history": [],
        "message": "History endpoint - connect to Neon DB for persistent storage",
    }