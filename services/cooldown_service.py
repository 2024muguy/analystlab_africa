"""
CV Architect Pro - Usage Cooldown Service
Implements waiting periods when users exhaust their tier limits.

When a user reaches their limit:
- Free tier: Wait 24 hours before next action (daily reset)
- Pro tier: Wait until monthly reset
- Premium/Admin: No waiting (unlimited)
"""

import logging
from typing import Dict, Optional
from datetime import datetime, timezone, timedelta

logger = logging.getLogger(__name__)


class CooldownService:
    """
    Manages waiting periods for users who have exhausted their tier limits.
    
    Different tiers have different cooldown behaviors:
    - Free: 24-hour cooldown after exhausting limit
    - Pro: Cooldown until next month (30 days)
    - Premium/Admin: No cooldown (unlimited)
    """
    
    # Cooldown durations per tier
    TIER_COOLDOWNS = {
        "free": {
            "duration_hours": 24,          # Wait 24 hours after limit reached
            "reset_type": "daily",          # Resets every 24 hours
        },
        "pro": {
            "duration_hours": 720,          # Wait 30 days (monthly cycle)
            "reset_type": "monthly",        # Resets at month boundary
        },
        "premium": {
            "duration_hours": 0,            # No cooldown
            "reset_type": "never",
        },
        "admin": {
            "duration_hours": 0,            # No cooldown
            "reset_type": "never",
        },
    }
    
    # Track when users hit their limits
    _limit_hit_timestamps: Dict[str, Dict[str, datetime]] = {}
    _reset_schedules: Dict[str, datetime] = {}
    
    def __init__(self):
        pass
    
    def _get_user_tier(self, user_id: str) -> str:
        """Get user's subscription tier."""
        try:
            from app import get_subscription_service
            subscription_service = get_subscription_service()
            return subscription_service.get_tier(user_id)
        except:
            return "free"
    
    def _get_cooldown_hours(self, user_id: str) -> int:
        """Get cooldown hours for user's tier."""
        tier = self._get_user_tier(user_id)
        return self.TIER_COOLDOWNS.get(tier, self.TIER_COOLDOWNS["free"])["duration_hours"]
    
    def mark_limit_reached(self, user_id: str, action: str):
        """
        Mark when a user has reached their limit for an action.
        Called when `subscription_service.check_rate_limit()` returns False.
        """
        if user_id not in self._limit_hit_timestamps:
            self._limit_hit_timestamps[user_id] = {}
        
        self._limit_hit_timestamps[user_id][action] = datetime.now(timezone.utc)
        
        # Set reset schedule if not already set
        if user_id not in self._reset_schedules:
            cooldown_hours = self._get_cooldown_hours(user_id)
            if cooldown_hours > 0:
                self._reset_schedules[user_id] = datetime.now(timezone.utc) + timedelta(hours=cooldown_hours)
        
        logger.info(f"User {user_id} hit limit for {action}. Cooldown until {self._reset_schedules.get(user_id)}")
    
    def is_on_cooldown(self, user_id: str, action: Optional[str] = None) -> bool:
        """
        Check if user is on cooldown (has exhausted their limits).
        """
        tier = self._get_user_tier(user_id)
        
        # Admin and premium never on cooldown
        if tier in ("admin", "premium"):
            return False
        
        # Check if user has hit any limit
        if user_id not in self._limit_hit_timestamps:
            return False
        
        if action:
            # Check specific action
            return action in self._limit_hit_timestamps[user_id]
        else:
            # Check any action
            return len(self._limit_hit_timestamps[user_id]) > 0
    
    def get_cooldown_expiry(self, user_id: str) -> Optional[datetime]:
        """
        Get when the user's cooldown expires.
        Returns None if not on cooldown.
        """
        tier = self._get_user_tier(user_id)
        if tier in ("admin", "premium"):
            return None
        
        return self._reset_schedules.get(user_id)
    
    def get_remaining_cooldown(self, user_id: str) -> Optional[Dict[str, int]]:
        """
        Get remaining cooldown time as dict {hours, minutes, seconds}.
        """
        expiry = self.get_cooldown_expiry(user_id)
        if not expiry:
            return None
        
        now = datetime.now(timezone.utc)
        remaining = expiry - now
        
        if remaining.total_seconds() <= 0:
            # Cooldown expired - reset
            self.reset_cooldown(user_id)
            return None
        
        total_seconds = int(remaining.total_seconds())
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        
        return {
            "hours": hours,
            "minutes": minutes,
            "seconds": seconds,
            "total_seconds": total_seconds,
            "expires_at": expiry.isoformat(),
        }
    
    def reset_cooldown(self, user_id: str):
        """Reset cooldown for a user (e.g., after upgrade or admin action)."""
        if user_id in self._limit_hit_timestamps:
            del self._limit_hit_timestamps[user_id]
        if user_id in self._reset_schedules:
            del self._reset_schedules[user_id]
    
    def check_and_enforce(self, user_id: str, action: str) -> Dict:
        """
        Combined check: Can the user perform this action?
        Returns dict with status info.
        """
        from app import get_subscription_service
        subscription_service = get_subscription_service()
        
        tier = self._get_user_tier(user_id)
        
        # Admin and premium always allowed
        if tier in ("admin", "premium"):
            return {
                "allowed": True,
                "reason": None,
                "tier": tier,
            }
        
        # Check if on cooldown
        if self.is_on_cooldown(user_id):
            remaining = self.get_remaining_cooldown(user_id)
            return {
                "allowed": False,
                "reason": "cooldown",
                "remaining": remaining,
                "tier": tier,
            }
        
        # Check rate limit
        has_quota = subscription_service.check_rate_limit(user_id, action)
        
        if not has_quota:
            # Mark limit reached - start cooldown
            self.mark_limit_reached(user_id, action)
            
            remaining = self.get_remaining_cooldown(user_id)
            return {
                "allowed": False,
                "reason": "limit_exceeded",
                "remaining": remaining,
                "tier": tier,
            }
        
        return {
            "allowed": True,
            "reason": None,
            "tier": tier,
        }
    
    def get_cooldown_status(self, user_id: str) -> Dict:
        """Get full cooldown status for a user."""
        tier = self._get_user_tier(user_id)
        remaining = self.get_remaining_cooldown(user_id)
        expiry = self.get_cooldown_expiry(user_id)
        
        # Get limits hit
        actions_hit = list(self._limit_hit_timestamps.get(user_id, {}).keys())
        
        return {
            "tier": tier,
            "is_on_cooldown": self.is_on_cooldown(user_id),
            "remaining": remaining,
            "expires_at": expiry.isoformat() if expiry else None,
            "actions_exhausted": actions_hit,
            "cooldown_policy": {
                "duration_hours": self.TIER_COOLDOWNS.get(tier, self.TIER_COOLDOWNS["free"])["duration_hours"],
                "reset_type": self.TIER_COOLDOWNS.get(tier, self.TIER_COOLDOWNS["free"])["reset_type"],
            },
        }