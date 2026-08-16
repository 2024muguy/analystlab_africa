"""
CV Architect Pro - Dashboard Route
API endpoints for dashboard overview and stats.
"""

from fastapi import APIRouter, HTTPException

router = APIRouter()


@router.get("/stats")
async def get_dashboard_stats():
    """Get dashboard statistics."""
    return {
        "current_ats_score": 82,
        "applications_in_motion": 3,
        "skills_matched_percent": 68,
        "hours_saved": 4.7,
        "recent_projects": [
            {
                "title": "Senior Product Designer",
                "company": "Northstar Health",
                "score": 82,
                "status": "In progress",
                "tone": "green",
            },
            {
                "title": "Product Design Lead",
                "company": "Lumen Labs",
                "score": 76,
                "status": "Draft",
                "tone": "yellow",
            },
            {
                "title": "Design Systems Manager",
                "company": "Orbit Commerce",
                "score": 91,
                "status": "Ready to export",
                "tone": "blue",
            },
        ],
        "usage": {
            "resumes_analyzed": 7,
            "monthly_limit": 10,
            "suggestions_accepted": 12,
        },
    }


@router.get("/quick-actions")
async def get_quick_actions():
    """Get quick action links."""
    return {
        "actions": [
            {"title": "Refine a resume", "description": "Match your story to a role", "route": "/resume-builder"},
            {"title": "Write a cover letter", "description": "Start with your strongest proof", "route": "/cover-letter"},
            {"title": "Find your skill gaps", "description": "Know what to learn next", "route": "/skills-gap"},
        ]
    }