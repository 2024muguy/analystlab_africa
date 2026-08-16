"""
CV Architect Pro - Subscription Models
Tier definitions, plan features, and rate limits.
"""

from enum import Enum
from typing import Dict, List


class SubscriptionTier(str, Enum):
    FREE = "free"
    PRO = "pro"
    PREMIUM = "premium"


class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"
    GUEST = "guest"


# ============================================================================
# TIER CONFIGURATIONS
# ============================================================================

TIER_CONFIGS: Dict[str, dict] = {
    "free": {
        "name": "Free",
        "display_name": "Free Plan",
        "description": "Get started with basic resume optimization",
        "price_monthly": 0,
        "price_yearly": 0,
        "currency": "USD",
        "features": {
            "templates": ["basic"],
            "export_formats": ["txt", "md"],
            "linkedin_import": False,
            "priority_processing": False,
            "ai_models": ["gemini-3.6-flash"],
        },
        "rate_limits": {
            "resume_optimizations": 3,
            "cover_letters": 1,
            "ats_checks": 5,
            "skills_gap_analyses": 2,
            "linkedin_imports": 0,
            "requests_per_minute": 5,
            "max_file_upload_mb": 5,
        },
    },
    "pro": {
        "name": "Pro",
        "display_name": "Pro Plan",
        "description": "For active job seekers who need more power",
        "price_monthly": 9,
        "price_yearly": 90,
        "currency": "USD",
        "features": {
            "templates": ["basic", "optimal"],
            "export_formats": ["txt", "md", "html", "json"],
            "linkedin_import": True,
            "priority_processing": False,
            "ai_models": ["gemini-3.6-flash", "gemini-2.5-pro"],
        },
        "rate_limits": {
            "resume_optimizations": 25,
            "cover_letters": 10,
            "ats_checks": 30,
            "skills_gap_analyses": 15,
            "linkedin_imports": 10,
            "requests_per_minute": 20,
            "max_file_upload_mb": 10,
        },
    },
    "premium": {
        "name": "Premium",
        "display_name": "Premium Plan",
        "description": "Unlimited everything with priority processing",
        "price_monthly": 29,
        "price_yearly": 290,
        "currency": "USD",
        "features": {
            "templates": ["basic", "optimal", "premium", "academic", "creative"],
            "export_formats": ["txt", "md", "html", "json", "pdf", "docx", "tex"],
            "linkedin_import": True,
            "priority_processing": True,
            "ai_models": ["gemini-3.6-flash", "gemini-2.5-pro", "gemini-3.1-pro"],
        },
        "rate_limits": {
            "resume_optimizations": -1,  # unlimited
            "cover_letters": -1,
            "ats_checks": -1,
            "skills_gap_analyses": -1,
            "linkedin_imports": -1,
            "requests_per_minute": 60,
            "max_file_upload_mb": 20,
        },
    },
    "admin": {
        "name": "Admin",
        "display_name": "Administrator",
        "description": "Unlimited access at all levels",
        "price_monthly": 0,
        "price_yearly": 0,
        "currency": "USD",
        "features": {
            "templates": ["basic", "optimal", "premium", "academic", "creative"],
            "export_formats": ["txt", "md", "html", "json", "pdf", "docx", "tex"],
            "linkedin_import": True,
            "priority_processing": True,
            "ai_models": ["gemini-3.6-flash", "gemini-2.5-pro", "gemini-3.1-pro", "gemini-omni-flash"],
        },
        "rate_limits": {
            "resume_optimizations": -1,
            "cover_letters": -1,
            "ats_checks": -1,
            "skills_gap_analyses": -1,
            "linkedin_imports": -1,
            "requests_per_minute": -1,  # unlimited
            "max_file_upload_mb": 50,
        },
    },
}


def get_tier_config(tier: str) -> dict:
    """Get configuration for a subscription tier."""
    return TIER_CONFIGS.get(tier, TIER_CONFIGS["free"])


def get_rate_limit(tier: str, action: str) -> int:
    """Get rate limit for a specific action."""
    config = get_tier_config(tier)
    return config["rate_limits"].get(action, 0)


def get_tier_features(tier: str) -> dict:
    """Get features for a tier."""
    config = get_tier_config(tier)
    return config["features"]


def get_all_templates_for_tier(tier: str) -> List[str]:
    """Get all CV templates available for a tier."""
    config = get_tier_config(tier)
    return config["features"]["templates"]


def has_template_access(tier: str, template_id: str) -> bool:
    """Check if a tier has access to a specific template."""
    templates = get_all_templates_for_tier(tier)
    return template_id in templates or tier in ("admin", "premium")