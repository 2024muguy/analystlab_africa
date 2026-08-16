"""
CV Architect Pro - Subscription Routes
Endpoints for subscription management, usage, and admin operations.
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, List

from auth.dependencies import get_current_user, get_current_admin
from services.subscription_service import SubscriptionService
from models.subscription import TIER_CONFIGS

router = APIRouter()

subscription_service = SubscriptionService()


class UpgradeRequest(BaseModel):
    tier: str
    billing_cycle: str = "monthly"
    payment_method: str = "card"
    transaction_id: Optional[str] = None


class AdminSetTierRequest(BaseModel):
    user_id: str
    tier: str


@router.get("/current")
async def get_current_subscription(user: dict = Depends(get_current_user)):
    return subscription_service.get_subscription(user["user_id"])


@router.get("/usage")
async def get_usage_summary(user: dict = Depends(get_current_user)):
    return subscription_service.get_usage_summary(user["user_id"])


@router.get("/plans")
async def get_plans():
    return {"plans": TIER_CONFIGS}


@router.get("/features")
async def get_features(user: dict = Depends(get_current_user)):
    return subscription_service.get_tier_features(user["user_id"])


@router.get("/check/{action}")
async def check_access(action: str, user: dict = Depends(get_current_user)):
    has_access = subscription_service.check_rate_limit(user["user_id"], action)
    summary = subscription_service.get_usage_summary(user["user_id"])
    
    return {
        "action": action,
        "has_access": has_access,
        "usage": summary["usage"].get(action, 0),
        "limit": summary["limits"].get(action, 0),
        "tier": summary["tier"],
    }


@router.post("/upgrade")
async def upgrade_subscription(
    request: UpgradeRequest,
    user: dict = Depends(get_current_user),
):
    if request.tier not in TIER_CONFIGS:
        raise HTTPException(status_code=400, detail=f"Invalid tier: {request.tier}")
    
    try:
        subscription = subscription_service.upgrade_subscription(
            user_id=user["user_id"],
            new_tier=request.tier,
            billing_cycle=request.billing_cycle,
            payment_method=request.payment_method,
            transaction_id=request.transaction_id,
        )
        return {"success": True, "subscription": subscription}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/cancel")
async def cancel_subscription(user: dict = Depends(get_current_user)):
    result = subscription_service.cancel_subscription(user["user_id"])
    return {"success": result}


# ============================================================================
# ADMIN ENDPOINTS
# ============================================================================

@router.get("/admin/all-subscriptions")
async def admin_list_subscriptions(admin: dict = Depends(get_current_admin)):
    return {"subscriptions": subscription_service.list_all_subscriptions()}


@router.get("/admin/all-usage")
async def admin_list_usage(admin: dict = Depends(get_current_admin)):
    return {"usage": subscription_service.list_all_usage()}


@router.post("/admin/set-tier")
async def admin_set_tier(
    request: AdminSetTierRequest,
    admin: dict = Depends(get_current_admin),
):
    try:
        subscription = subscription_service.set_tier(request.user_id, request.tier)
        return {"success": True, "subscription": subscription}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/admin/grant-admin")
async def admin_grant(user_id: str, admin: dict = Depends(get_current_admin)):
    subscription = subscription_service.grant_admin_access(user_id)
    return {"success": True, "subscription": subscription}


@router.post("/admin/revoke")
async def admin_revoke(user_id: str, admin: dict = Depends(get_current_admin)):
    subscription = subscription_service.revoke_access(user_id)
    return {"success": True, "subscription": subscription}