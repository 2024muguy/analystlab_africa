"""
CV Architect Pro - FastAPI Backend Server
Multi-Agent AI Resume Engineering Platform API

Run with: uvicorn app:app --reload --port 8000
"""

import os
import sys
import json
import logging
from dotenv import load_dotenv
from pathlib import Path

# Add project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================================================
# FASTAPI IMPORTS
# ============================================================================

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

# ============================================================================
# LANGUAGE CONFIGURATION LOADER (Global)
# ============================================================================

LANGUAGES: dict = {}


def load_languages() -> dict:
    """
    Load languages dynamically from JSON config file.
    Falls back to minimal English if file not found.
    """
    config_path = Path(__file__).parent / 'config' / 'languages.json'
    
    if config_path.exists():
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                languages = json.load(f)
                logger.info(f"Loaded {len(languages)} languages from config")
                return languages
        except Exception as e:
            logger.error(f"Failed to load languages.json: {e}")
    
    logger.warning("Using fallback English-only language config")
    return {
        "en": {
            "label": "English",
            "locale": "en-US",
            "direction": "ltr",
            "date_format_example": "Oct 8, 2024",
            "cover_copy": {
                "greeting": "Hi {company} team,",
                "paragraph1": "I'm excited to apply for the {role} role.",
                "paragraph2": "I'd bring systems thinking, close partnership, and measurable follow-through.",
                "closing": "I'd welcome the chance to talk.",
                "signoff": "Alex Rivera",
                "date_label": "Letter date",
                "format_note": "Month day, year"
            },
            "resume_copy": {
                "profile": "Profile",
                "experience": "Experience",
                "selected_skills": "Selected skills",
                "education": "Education",
                "present": "Present",
                "updated": "Last updated",
                "export_title": "Your resume is ready.",
                "export_body": "Optimized and formatted.",
                "ats_score": "ATS score",
                "keywords_matched": "Keywords matched",
                "pages_reviewed": "Pages reviewed",
                "review_again": "Review again",
                "export_pdf": "Export as PDF"
            }
        }
    }


def get_translation(lang_code: str, key_path: str, **kwargs) -> str:
    """
    Get a translated string by dot-notation key path.
    Example: get_translation('fr', 'cover_copy.greeting', company='Acme')
    """
    global LANGUAGES
    lang_data = LANGUAGES.get(lang_code, LANGUAGES.get('en', {}))
    
    value = lang_data
    for key in key_path.split('.'):
        if isinstance(value, dict) and key in value:
            value = value[key]
        else:
            en_data = LANGUAGES.get('en', {})
            for en_key in key_path.split('.'):
                if isinstance(en_data, dict) and en_key in en_data:
                    en_data = en_data[en_key]
                else:
                    return key_path
            value = en_data
            break
    
    if isinstance(value, str) and kwargs:
        for k, v in kwargs.items():
            value = value.replace(f'{{{k}}}', str(v))
    
    return value if isinstance(value, str) else key_path


def get_language_info(lang_code: str) -> dict:
    """Get full language metadata."""
    return LANGUAGES.get(lang_code, LANGUAGES.get('en', {}))


# ============================================================================
# SERVICE SINGLETONS (lazy-loaded)
# ============================================================================

_swarm = None
_pipeline = None
_resume_service = None
_cover_letter_service = None
_ats_service = None
_profile_service = None
_job_service = None
_version_service = None


def get_swarm():
    """Get or create SwarmOrchestrator singleton."""
    global _swarm
    if _swarm is None:
        from agents.swarm_orchestrator import SwarmOrchestrator
        _swarm = SwarmOrchestrator()
        logger.info("SwarmOrchestrator initialized")
    return _swarm


def get_pipeline():
    """Get or create GraphPipeline singleton."""
    global _pipeline
    if _pipeline is None:
        from agents.graph_pipeline import GraphPipeline
        _pipeline = GraphPipeline(get_swarm())
    return _pipeline


def get_resume_service():
    global _resume_service
    if _resume_service is None:
        from services.resume_service import ResumeService
        _resume_service = ResumeService(get_swarm())
    return _resume_service


def get_cover_letter_service():
    global _cover_letter_service
    if _cover_letter_service is None:
        from services.cover_letter_service import CoverLetterService
        _cover_letter_service = CoverLetterService(get_swarm())
    return _cover_letter_service


def get_ats_service():
    global _ats_service
    if _ats_service is None:
        from services.ats_service import ATSService
        _ats_service = ATSService()
    return _ats_service


def get_profile_service():
    global _profile_service
    if _profile_service is None:
        from services.profile_service import ProfileService
        _profile_service = ProfileService()
    return _profile_service


def get_job_service():
    global _job_service
    if _job_service is None:
        from services.job_service import JobService
        _job_service = JobService()
    return _job_service


def get_version_service():
    global _version_service
    if _version_service is None:
        from services.version_service import VersionService
        _version_service = VersionService()
    return _version_service


# ============================================================================
# SUBSCRIPTION SERVICE SINGLETON
# ============================================================================

_subscription_service = None


def get_subscription_service():
    """Get or create SubscriptionService singleton."""
    global _subscription_service
    if _subscription_service is None:
        from services.subscription_service import SubscriptionService
        _subscription_service = SubscriptionService()
    return _subscription_service


_cooldown_service = None


def get_cooldown_service():
    """Get or create CooldownService singleton."""
    global _cooldown_service
    if _cooldown_service is None:
        from services.cooldown_service import CooldownService
        _cooldown_service = CooldownService()
    return _cooldown_service



# ============================================================================
# CHECK API KEY & DATABASE
# ============================================================================

def check_api_key() -> bool:
    """Check if Gemini API key is configured."""
    for key_name in ["GEMINI_API_KEY", "GOOGLE_API_KEY", "GEMINI_KEY", "GOOGLE_GEMINI_API_KEY"]:
        api_key = os.getenv(key_name)
        if api_key and "your-" not in api_key.lower():
            return True
    return False


def init_database() -> bool:
    """Initialize Neon DB connection."""
    try:
        from database.connection import init_database as db_init
        from database.session import db_session
        from sqlalchemy import text
        
        db_init()
        with db_session() as session:
            session.execute(text("SELECT 1"))
        
        logger.info("Neon DB connected successfully")
        return True
    except Exception as e:
        logger.warning(f"Database connection failed: {e}")
        return False


# ============================================================================
# FASTAPI APP INITIALIZATION
# ============================================================================

app = FastAPI(
    title="CV Architect Pro API",
    description="Multi-Agent AI Resume Engineering Platform with Auth & Subscriptions",
    version="3.0.0",
)

# CORS - allow React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "http://localhost:8501",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load languages at startup
LANGUAGES = load_languages()

# Initialize database at startup
db_connected = init_database()
api_key_valid = check_api_key()


# ============================================================================
# HEALTH CHECK ENDPOINT
# ============================================================================

@app.get("/api/health")
async def health_check():
    """Check API status."""
    return {
        "status": "ok",
        "version": "2.0.0",
        "api_key_valid": api_key_valid,
        "database_connected": db_connected,
        "languages_loaded": len(LANGUAGES),
        "auth_enabled": True,
        "subscription_enabled": True,
    }


# ============================================================================
# LANGUAGE ENDPOINTS
# ============================================================================

@app.get("/api/languages")
async def get_languages():
    """Get all supported languages."""
    return {
        "languages": LANGUAGES,
        "default": "en",
    }


@app.get("/api/languages/{lang_code}")
async def get_language(lang_code: str):
    """Get a specific language config."""
    info = get_language_info(lang_code)
    if not info:
        raise HTTPException(status_code=404, detail=f"Language '{lang_code}' not found")
    return info


# ============================================================================
# INCLUDE ROUTERS
# ============================================================================

from routes.dashboard import router as dashboard_router
from routes.resume_builder import router as resume_builder_router
from routes.cover_letter import router as cover_letter_router
from routes.skills_gap import router as skills_gap_router
from routes.ats_checker import router as ats_checker_router
from routes.domain_settings import router as domain_settings_router
from routes.version_history import router as version_history_router

# Auth and Subscription routers
from routes.auth import router as auth_router
from routes.subscription import router as subscription_router
from routes.cooldown import router as cooldown_router
from routes.password_reset import router as password_reset_router
from routes.streaming import router as streaming_router
from routes.storage import router as storage_router

app.include_router(dashboard_router, prefix="/api/dashboard", tags=["Dashboard"])
app.include_router(resume_builder_router, prefix="/api/resume", tags=["Resume Builder"])
app.include_router(cover_letter_router, prefix="/api/cover-letter", tags=["Cover Letter"])
app.include_router(skills_gap_router, prefix="/api/skills-gap", tags=["Skills Gap"])
app.include_router(ats_checker_router, prefix="/api/ats", tags=["ATS Checker"])
app.include_router(domain_settings_router, prefix="/api/domains", tags=["Domain Settings"])
app.include_router(version_history_router, prefix="/api/version", tags=["Version History"])

# Auth & Subscription
app.include_router(auth_router, prefix="/api/auth", tags=["Authentication"])
app.include_router(subscription_router, prefix="/api/subscription", tags=["Subscription"])
app.include_router(cooldown_router, prefix="/api/cooldown", tags=["Cooldown"])
app.include_router(password_reset_router, prefix="/api/password", tags=["Password Reset"])
app.include_router(streaming_router, prefix="/api/stream", tags=["Streaming"])
app.include_router(storage_router, prefix="/api/storage", tags=["Storage"])


# ============================================================================
# RUN
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
    