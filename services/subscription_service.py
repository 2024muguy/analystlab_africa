"""
CV Architect Pro - Subscription Service
Manages user subscriptions, tiers, usage tracking, and rate limiting.
Integrates with auth user store for role-based tier assignment.
"""

import logging
from typing import Dict, Any, Optional, List
from datetime import datetime, timezone, timedelta

from models.subscription import (
    TIER_CONFIGS,
    get_tier_config,
    get_rate_limit,
    get_tier_features,
)

logger = logging.getLogger(__name__)


class SubscriptionService:
    """Service for subscription and usage management."""
    
    def __init__(self):
        """Initialize with in-memory stores."""
        self._subscriptions: Dict[str, dict] = {}
        self._usage: Dict[str, Dict[str, int]] = {}
    
    def _get_user_tier_from_auth(self, user_id: str) -> Optional[str]:
        """
        Check auth user store for role-based tier.
        Admins should always have 'admin' tier.
        """
        try:
            from routes.auth import _users_db
            for email, user in _users_db.items():
                if user.get("id") == user_id:
                    if user.get("role") == "admin":
                        return "admin"
                    return user.get("subscription_tier", "free")
        except ImportError:
            pass
        return None
    
    def get_subscription(self, user_id: str) -> dict:
        """Get user's subscription."""
        # Check auth store first for admin role
        auth_tier = self._get_user_tier_from_auth(user_id)
        if auth_tier == "admin":
            config = TIER_CONFIGS["admin"]
            return {
                "tier": "admin",
                "name": config["name"],
                "display_name": config["display_name"],
                "started_at": datetime.now(timezone.utc).isoformat(),
                "renews_at": None,
                "active": True,
                "payment_method": None,
                "billing_cycle": None,
                "price": 0,
                "is_admin": True,
            }
        
        sub = self._subscriptions.get(user_id)
        if not sub:
            return {
                "tier": "free",
                "name": "Free",
                "display_name": "Free Plan",
                "started_at": datetime.now(timezone.utc).isoformat(),
                "renews_at": None,
                "active": True,
                "payment_method": None,
                "billing_cycle": None,
                "price": 0,
            }
        return sub
    
    def get_tier(self, user_id: str) -> str:
        """Get user's tier."""
        auth_tier = self._get_user_tier_from_auth(user_id)
        if auth_tier == "admin":
            return "admin"
        
        sub = self._subscriptions.get(user_id)
        if sub:
            return sub.get("tier", "free")
        return auth_tier or "free"
    
    def set_tier(self, user_id: str, tier: str) -> dict:
        """Directly set user's tier."""
        if tier not in TIER_CONFIGS:
            raise ValueError(f"Invalid tier: {tier}")
        
        config = TIER_CONFIGS[tier]
        now = datetime.now(timezone.utc)
        
        subscription = {
            "tier": tier,
            "name": config["name"],
            "display_name": config["display_name"],
            "started_at": now.isoformat(),
            "renews_at": (now + timedelta(days=30)).isoformat(),
            "active": True,
            "payment_method": "admin_set",
            "billing_cycle": "monthly",
            "price": 0,
        }
        self._subscriptions[user_id] = subscription
        return subscription
    
    def upgrade_subscription(
        self,
        user_id: str,
        new_tier: str,
        payment_method: str = "card",
        billing_cycle: str = "monthly",
        transaction_id: Optional[str] = None,
    ) -> dict:
        """Upgrade user's subscription."""
        if new_tier not in TIER_CONFIGS:
            raise ValueError(f"Invalid tier: {new_tier}")
        
        config = TIER_CONFIGS[new_tier]
        now = datetime.now(timezone.utc)
        
        subscription = {
            "tier": new_tier,
            "name": config["name"],
            "display_name": config["display_name"],
            "started_at": now.isoformat(),
            "renews_at": (now + timedelta(days=30 if billing_cycle == "monthly" else 365)).isoformat(),
            "active": True,
            "payment_method": payment_method,
            "billing_cycle": billing_cycle,
            "price": config.get(f"price_{billing_cycle}", config["price_monthly"]),
            "transaction_id": transaction_id,
        }
        
        self._subscriptions[user_id] = subscription
        logger.info(f"User {user_id} upgraded to {new_tier}")
        return subscription
    
    def cancel_subscription(self, user_id: str) -> bool:
        """Cancel subscription."""
        if user_id in self._subscriptions:
            self._subscriptions[user_id]["active"] = False
            return True
        return False
    
    def get_tier_features(self, user_id: str) -> dict:
        """Get features for user's tier."""
        tier = self.get_tier(user_id)
        return get_tier_features(tier)
    
    def has_template_access(self, user_id: str, template_id: str) -> bool:
        """Check template access."""
        tier = self.get_tier(user_id)
        if tier == "admin":
            return True
        features = get_tier_features(tier)
        return template_id in features.get("templates", [])
    
    def check_rate_limit(self, user_id: str, action: str) -> bool:
        """Check rate limit."""
        tier = self.get_tier(user_id)
        if tier == "admin":
            return True
        
        limit = get_rate_limit(tier, action)
        if limit == -1:
            return True
        
        current = self.get_usage(user_id).get(action, 0)
        return current < limit
    
    def increment_usage(self, user_id: str, action: str) -> int:
        """Increment usage."""
        if user_id not in self._usage:
            self._usage[user_id] = {}
        self._usage[user_id][action] = self._usage[user_id].get(action, 0) + 1
        return self._usage[user_id][action]
    
    def get_usage(self, user_id: str) -> Dict[str, int]:
        """Get user usage."""
        return self._usage.get(user_id, {})
    
    def get_usage_summary(self, user_id: str) -> dict:
        """Get usage summary."""
        tier = self.get_tier(user_id)
        config = get_tier_config(tier)
        
        return {
            "tier": tier,
            "tier_name": config["display_name"],
            "subscription": self.get_subscription(user_id),
            "usage": self.get_usage(user_id),
            "limits": config["rate_limits"],
            "features": config["features"],
        }
    
    def reset_usage(self, user_id: str):
        """Reset usage."""
        self._usage[user_id] = {}
    
    def list_all_subscriptions(self) -> List[dict]:
        """Admin: List all subscriptions."""
        return [
            {"user_id": uid, **sub}
            for uid, sub in self._subscriptions.items()
        ]
    
    def list_all_usage(self) -> Dict[str, dict]:
        """Admin: List all usage."""
        return self._usage
    
    def grant_admin_access(self, user_id: str) -> dict:
        """Admin: Grant admin tier."""
        return self.set_tier(user_id, "admin")
    
    def revoke_access(self, user_id: str) -> dict:
        """Admin: Revoke access."""
        return self.set_tier(user_id, "free")
