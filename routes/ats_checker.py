"""
CV Architect Pro - ATS Checker Route
API endpoints for ATS compatibility scoring with cooldown enforcement.
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
import logging
import json

from auth.dependencies import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter()


class ATSScoreRequest(BaseModel):
    resume_text: str = Field(..., min_length=10)
    job_description: str = Field(..., min_length=10)


def _convert_to_jsonable(obj):
    """Recursively convert numpy types and dataclasses to JSON-safe Python types."""
    import numpy as np
    
    if obj is None:
        return None
    elif isinstance(obj, dict):
        return {k: _convert_to_jsonable(v) for k, v in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [_convert_to_jsonable(v) for v in obj]
    elif isinstance(obj, (np.bool_, np.integer, np.floating)):
        return obj.item()
    elif isinstance(obj, (bool, int, float, str)):
        return obj
    elif hasattr(obj, '__dataclass_fields__'):
        return _convert_to_jsonable({k: getattr(obj, k) for k in obj.__dataclass_fields__})
    elif hasattr(obj, '__dict__'):
        return _convert_to_jsonable(vars(obj))
    else:
        return str(obj)


@router.post("/score")
async def score_resume(
    request: ATSScoreRequest,
    user: dict = Depends(get_current_user),
):
    """
    Score resume ATS compatibility with:
    - Authentication required
    - Cooldown enforcement
    - Rate limiting per subscription tier
    """
    from app import get_subscription_service, get_cooldown_service
    
    user_id = user["user_id"]
    subscription_service = get_subscription_service()
    cooldown_service = get_cooldown_service()
    
    # Check cooldown
    access = cooldown_service.check_and_enforce(user_id, "ats_checks")
    
    if not access["allowed"]:
        raise HTTPException(
            status_code=429,
            detail={
                "message": "ATS check limit reached. Please upgrade your plan or wait.",
                "remaining_cooldown": access["remaining"],
                "tier": access["tier"],
                "upgrade_url": "/api/subscription/plans",
            }
        )
    
    try:
        from mcp_servers.stateless.ats_scorer import ATSScoringServer
        result = ATSScoringServer.score(request.resume_text, request.job_description)
        
        response = {
            "success": True,
            "overall_score": float(result.overall_score),
            "breakdown": _convert_to_jsonable(result.breakdown),
            "matched_keywords": list(result.matched_keywords),
            "missing_keywords": list(result.missing_keywords),
            "suggestions": list(result.suggestions),
            "ats_friendly": bool(result.ats_friendly),
            "estimated_ranking": str(result.estimated_ranking) if result.estimated_ranking else None,
        }
        
        # Increment usage
        subscription_service.increment_usage(user_id, "ats_checks")
        
        # Get remaining quota
        summary = subscription_service.get_usage_summary(user_id)
        limit = summary["limits"].get("ats_checks", 0)
        used = summary["usage"].get("ats_checks", 0)
        
        response["usage_remaining"] = None if limit == -1 else max(0, limit - used)
        
        return json.loads(json.dumps(response, default=str))
    except Exception as e:
        logger.error(f"ATS scoring failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/quota")
async def get_ats_quota(user: dict = Depends(get_current_user)):
    """Get ATS check quota for current user."""
    from app import get_subscription_service, get_cooldown_service
    
    user_id = user["user_id"]
    subscription_service = get_subscription_service()
    cooldown_service = get_cooldown_service()
    
    summary = subscription_service.get_usage_summary(user_id)
    limit = summary["limits"].get("ats_checks", 0)
    used = summary["usage"].get("ats_checks", 0)
    
    return {
        "action": "ats_checks",
        "tier": summary["tier"],
        "limit": limit,
        "used": used,
        "remaining": None if limit == -1 else max(0, limit - used),
        "is_unlimited": limit == -1,
        "cooldown_status": cooldown_service.get_cooldown_status(user_id),
    }