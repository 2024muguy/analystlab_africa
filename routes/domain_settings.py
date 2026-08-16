"""
CV Architect Pro - Domain Settings Route
API endpoints for domain agent configuration.
"""

from fastapi import APIRouter

router = APIRouter()


@router.get("")
async def get_domains():
    """Get all available domain agents."""
    domains = [
        {"name": "Medical & Healthcare", "specialty": "Clinical, HIPAA, EMR/EHR", "readiness": 92},
        {"name": "Legal", "specialty": "Litigation, Compliance", "readiness": 90},
        {"name": "Engineering & Tech", "specialty": "Tech stacks, Cloud", "readiness": 94},
        {"name": "Business & Finance", "specialty": "ROI, Strategy", "readiness": 88},
        {"name": "Public Relations", "specialty": "Media, Campaigns", "readiness": 87},
        {"name": "Academic & Research", "specialty": "Publications, Grants", "readiness": 91},
        {"name": "General", "specialty": "Cross-industry", "readiness": 85},
    ]
    return {"domains": domains}


@router.get("/recommendations")
async def get_template_recommendations():
    """Get template recommendations per domain."""
    recommendations = [
        {"domain": "Medical & Healthcare", "template": "Basic Professional", "reason": "Maximum ATS compatibility for hospital systems"},
        {"domain": "Legal", "template": "Basic Professional", "reason": "Traditional format preferred by law firms"},
        {"domain": "Engineering & Tech", "template": "Optimal Modern", "reason": "Balance of technical skills display and ATS compatibility"},
        {"domain": "Business & Finance", "template": "Premium Executive", "reason": "Executive format for leadership roles"},
        {"domain": "Public Relations", "template": "Creative Portfolio", "reason": "Showcase campaigns and creative work"},
        {"domain": "Academic", "template": "Academic & Research", "reason": "Publication-focused format"},
    ]
    return {"recommendations": recommendations}