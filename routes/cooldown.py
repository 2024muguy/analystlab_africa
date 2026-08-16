"""
CV Architect Pro - Cooldown Routes
Endpoints for checking usage-based cooldowns.
"""

from fastapi import APIRouter, Depends, HTTPException
from auth.dependencies import get_current_user, get_current_admin
from pydantic import BaseModel

router = APIRouter()


@router.get("/status")
async def get_cooldown_status(user: dict = Depends(get_current_user)):
    """Get current cooldown status."""
    from app import get_cooldown_service
    cooldown_service = get_cooldown_service()
    return cooldown_service.get_cooldown_status(user["user_id"])


@router.get("/check/{action}")
async def check_action_access(action: str, user: dict = Depends(get_current_user)):
    """Check if user can perform an action (with cooldown enforcement)."""
    from app import get_cooldown_service
    cooldown_service = get_cooldown_service()
    return cooldown_service.check_and_enforce(user["user_id"], action)


@router.get("/remaining")
async def get_remaining_cooldown(user: dict = Depends(get_current_user)):
    """Get remaining cooldown time."""
    from app import get_cooldown_service
    cooldown_service = get_cooldown_service()
    remaining = cooldown_service.get_remaining_cooldown(user["user_id"])
    return {"remaining": remaining}


# ============================================================================
# ADMIN ENDPOINTS
# ============================================================================

@router.post("/admin/reset/{user_id}")
async def admin_reset_cooldown(user_id: str, admin: dict = Depends(get_current_admin)):
    """Admin: Reset cooldown for a user."""
    from app import get_cooldown_service
    cooldown_service = get_cooldown_service()
    cooldown_service.reset_cooldown(user_id)
    return {"success": True, "message": f"Cooldown reset for user {user_id}"}


@router.get("/admin/all-cooldowns")
async def admin_list_cooldowns(admin: dict = Depends(get_current_admin)):
    """Admin: List all users on cooldown."""
    from app import get_cooldown_service
    cooldown_service = get_cooldown_service()
    
    all_cooldowns = []
    for user_id in cooldown_service._limit_hit_timestamps:
        status = cooldown_service.get_cooldown_status(user_id)
        all_cooldowns.append({
            "user_id": user_id,
            **status,
        })
    
    return {"cooldowns": all_cooldowns}