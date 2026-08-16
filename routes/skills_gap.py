"""
CV Architect Pro - Skills Gap Route
API endpoints for skills gap analysis with cooldown enforcement.
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
import logging

from auth.dependencies import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter()


class SkillsGapRequest(BaseModel):
    resume_text: str = Field(..., min_length=10)
    job_description: str = Field(..., min_length=10)


@router.post("/analyze")
async def analyze_skills_gap(
    request: SkillsGapRequest,
    user: dict = Depends(get_current_user),
):
    """
    Analyze skills gap with:
    - Authentication required
    - Cooldown enforcement
    - Rate limiting per subscription tier
    """
    from app import get_subscription_service, get_cooldown_service, get_swarm
    
    user_id = user["user_id"]
    subscription_service = get_subscription_service()
    cooldown_service = get_cooldown_service()
    
    # Check cooldown
    access = cooldown_service.check_and_enforce(user_id, "skills_gap_analyses")
    
    if not access["allowed"]:
        if access["reason"] == "cooldown":
            raise HTTPException(
                status_code=429,
                detail={
                    "message": "You've reached your monthly skills gap analysis limit. Please upgrade or wait.",
                    "remaining_cooldown": access["remaining"],
                    "tier": access["tier"],
                    "upgrade_url": "/api/subscription/plans",
                }
            )
        elif access["reason"] == "limit_exceeded":
            raise HTTPException(
                status_code=429,
                detail={
                    "message": "Skills gap analysis limit exceeded. Cooldown started.",
                    "remaining_cooldown": access["remaining"],
                    "tier": access["tier"],
                }
            )
    
    try:
        swarm = get_swarm()
        result = swarm.analyze_skills_gap(
            resume_text=request.resume_text,
            job_description=request.job_description,
        )
        
        # Increment usage after successful analysis
        if result.success:
            subscription_service.increment_usage(user_id, "skills_gap_analyses")
            
            # Get remaining quota
            summary = subscription_service.get_usage_summary(user_id)
            limit = summary["limits"].get("skills_gap_analyses", 0)
            used = summary["usage"].get("skills_gap_analyses", 0)
            remaining = None if limit == -1 else max(0, limit - used)
        else:
            remaining = None
        
        return {
            "success": result.success,
            "content": result.content,
            "confidence": result.confidence_score,
            "error": result.error if not result.success else None,
            "usage_remaining": remaining,
        }
    except Exception as e:
        logger.error(f"Skills gap analysis failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/quota")
async def get_skills_gap_quota(user: dict = Depends(get_current_user)):
    """
    Get skills gap analysis quota for current user.
    """
    from app import get_subscription_service, get_cooldown_service
    
    user_id = user["user_id"]
    subscription_service = get_subscription_service()
    cooldown_service = get_cooldown_service()
    
    summary = subscription_service.get_usage_summary(user_id)
    limit = summary["limits"].get("skills_gap_analyses", 0)
    used = summary["usage"].get("skills_gap_analyses", 0)
    
    return {
        "action": "skills_gap_analyses",
        "tier": summary["tier"],
        "tier_name": summary["tier_name"],
        "limit": limit,
        "used": used,
        "remaining": None if limit == -1 else max(0, limit - used),
        "is_unlimited": limit == -1,
        "cooldown_status": cooldown_service.get_cooldown_status(user_id),
    }


@router.get("/history")
async def get_skills_gap_history(user: dict = Depends(get_current_user)):
    """
    Get user's skills gap analysis history.
    (Connect to database for production persistence)
    """
    return {
        "history": [],
        "total_analyses": 0,
        "message": "History endpoint - connect to Neon DB for persistent storage",
    }