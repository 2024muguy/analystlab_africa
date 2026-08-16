"""
CV Architect Pro - Password Reset Routes
Email-based password reset endpoints.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from typing import Optional
import uuid
import os
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

_reset_tokens: dict = {}


class RequestResetRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str


@router.post("/request")
async def request_password_reset(request: RequestResetRequest):
    """Request a password reset (sends token via email)."""
    email = request.email.lower()
    token = str(uuid.uuid4())
    _reset_tokens[token] = email
    
    # In production: Send email with token
    logger.info(f"Password reset requested for {email}. Token: {token}")
    
    return {"success": True, "message": "If the email exists, a reset link has been sent."}


@router.post("/reset")
async def reset_password(request: ResetPasswordRequest):
    """Reset password using token."""
    email = _reset_tokens.get(request.token)
    if not email:
        raise HTTPException(status_code=400, detail="Invalid or expired token")
    
    if len(request.new_password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")
    
    # Update password in DB
    from routes.auth import _find_user_by_email
    from auth.password import hash_password
    from database.connection import get_session
    from database.repositories.user_repository import UserRepository
    
    session = get_session()
    try:
        repo = UserRepository(session)
        user = repo.get_by_email(email)
        if user:
            prefs = user.preferences or {}
            prefs["hashed_password"] = hash_password(request.new_password)
            user.preferences = prefs
            session.commit()
            
            # Cleanup token
            del _reset_tokens[request.token]
            
            return {"success": True, "message": "Password reset successfully"}
        else:
            raise HTTPException(status_code=404, detail="User not found")
    finally:
        session.close()
