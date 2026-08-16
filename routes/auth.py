"""
CV Architect Pro - Auth Routes (Fixed DB Session)
Uses get_session() for proper database access.
"""

from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime, timezone
import logging
import uuid
import os

from auth.jwt_handler import create_access_token, create_refresh_token, validate_refresh_token
from auth.password import hash_password, verify_password
from auth.dependencies import get_current_user, get_current_admin

logger = logging.getLogger(__name__)

router = APIRouter()

ADMIN_EMAILS = [
    e.strip().lower()
    for e in os.getenv("ADMIN_EMAILS", "admin@cvarchitect.pro,admin@analystlab.africa").split(",")
    if e.strip()
]


def _is_admin_email(email: str) -> bool:
    return email.lower() in ADMIN_EMAILS


def _get_session():
    """Get a database session directly."""
    from database.connection import get_session
    return get_session()


def _find_user_by_email(email: str) -> Optional[dict]:
    """Find user in database by email."""
    from database.repositories.user_repository import UserRepository
    
    session = _get_session()
    try:
        repo = UserRepository(session)
        user = repo.get_by_email(email.lower())
        
        if not user:
            return None
        
        prefs = user.preferences or {}
        
        return {
            "id": user.id,
            "email": user.email,
            "name": user.name or email.split('@')[0],
            "role": prefs.get("role", "admin" if _is_admin_email(user.email) else "user"),
            "hashed_password": prefs.get("hashed_password", ""),
            "preferences": prefs,
            "subscription_tier": prefs.get(
                "subscription_tier",
                "admin" if _is_admin_email(user.email) else "free"
            ),
            "created_at": user.created_at.isoformat() if user.created_at else datetime.now(timezone.utc).isoformat(),
        }
    except Exception as e:
        logger.error(f"Error finding user: {e}")
        return None
    finally:
        session.close()


def _create_user_in_db(email: str, password: str, name: Optional[str] = None) -> dict:
    """Create user in database."""
    from database.repositories.user_repository import UserRepository
    
    session = _get_session()
    try:
        repo = UserRepository(session)
        
        existing = repo.get_by_email(email.lower())
        if existing:
            raise HTTPException(status_code=409, detail="Email already registered")
        
        role = "admin" if _is_admin_email(email) else "user"
        tier = "admin" if role == "admin" else "free"
        
        preferences = {
            "default_template": "basic",
            "default_language": "en",
            "auto_approve": False,
            "stream_responses": True,
            "show_confidence_scores": True,
            "hashed_password": hash_password(password),
            "subscription_tier": tier,
            "role": role,
        }
        
        user = repo.create(email=email.lower(), name=name or email.split('@')[0])
        user.preferences = preferences
        session.commit()
        
        logger.info(f"Created user in DB: {user.id} ({email})")
        
        return {
            "id": user.id,
            "email": user.email,
            "name": user.name,
            "role": role,
            "hashed_password": preferences["hashed_password"],
            "preferences": preferences,
            "subscription_tier": tier,
            "created_at": user.created_at.isoformat() if user.created_at else datetime.now(timezone.utc).isoformat(),
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to create user: {e}")
        session.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    finally:
        session.close()


class SignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)
    name: Optional[str] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = 1800
    user: dict


def _build_token_response(user: dict) -> TokenResponse:
    access_token = create_access_token(
        user_id=user["id"],
        email=user["email"],
        role=user["role"],
    )
    refresh_token = create_refresh_token(user["id"], user["email"])
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user={
            "id": user["id"],
            "email": user["email"],
            "name": user["name"],
            "role": user["role"],
            "subscription_tier": user["subscription_tier"],
            "preferences": {
                k: v for k, v in user["preferences"].items()
                if k != "hashed_password"
            },
        }
    )


def _seed_admins():
    """Seed admin users if they don't exist."""
    admin_password = os.getenv("ADMIN_PASSWORD", "admin12345")
    
    for email in ADMIN_EMAILS:
        if not email:
            continue
        existing = _find_user_by_email(email)
        if not existing:
            try:
                _create_user_in_db(email, admin_password, "Administrator")
                logger.info(f"Seeded admin: {email}")
            except HTTPException as e:
                if e.status_code == 409:
                    logger.info(f"Admin exists: {email}")
                else:
                    logger.warning(f"Failed to seed admin {email}: {e}")


# Seed at startup
_seed_admins()


@router.post("/signup", response_model=TokenResponse)
async def signup(request: SignupRequest):
    email = request.email.lower()
    existing = _find_user_by_email(email)
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")
    user = _create_user_in_db(email, request.password, request.name)
    return _build_token_response(user)


@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    email = request.email.lower()
    user = _find_user_by_email(email)
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    if not verify_password(request.password, user.get("hashed_password", "")):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    return _build_token_response(user)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(request: RefreshTokenRequest):
    payload = validate_refresh_token(request.refresh_token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token")
    
    email = payload.get("email", "").lower()
    user = _find_user_by_email(email)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    return _build_token_response(user)


@router.get("/me")
async def get_me(user: dict = Depends(get_current_user)):
    email = user["email"].lower()
    db_user = _find_user_by_email(email)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "id": db_user["id"],
        "email": db_user["email"],
        "name": db_user["name"],
        "role": db_user["role"],
        "subscription_tier": db_user["subscription_tier"],
        "preferences": {
            k: v for k, v in db_user["preferences"].items()
            if k != "hashed_password"
        },
        "created_at": db_user["created_at"],
    }