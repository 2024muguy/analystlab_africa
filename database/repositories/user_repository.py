"""
CV Architect Pro - User Repository
Data access layer for user profiles.
"""

import logging
from typing import Optional, List
from sqlalchemy.orm import Session

from database.models import User

logger = logging.getLogger(__name__)


class UserRepository:
    """Repository for User model operations."""
    
    def __init__(self, session: Session):
        """Initialize with database session."""
        self.session = session
    
    def create(self, email: Optional[str] = None, name: Optional[str] = None) -> User:
        """Create a new user."""
        user = User(email=email, name=name)
        self.session.add(user)
        self.session.flush()
        logger.info(f"Created user: {user.id}")
        return user
    
    def get_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID."""
        return self.session.query(User).filter(User.id == user_id).first()
    
    def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        return self.session.query(User).filter(User.email == email).first()
    
    def get_or_create(self, email: Optional[str] = None) -> User:
        """Get existing user or create new one."""
        if email:
            user = self.get_by_email(email)
            if user:
                return user
        return self.create(email=email)
    
    def update_preferences(self, user_id: str, preferences: dict) -> bool:
        """Update user preferences."""
        user = self.get_by_id(user_id)
        if user:
            user.preferences.update(preferences)
            self.session.flush()
            return True
        return False
    
    def list_all(self, limit: int = 100) -> List[User]:
        """List all users."""
        return self.session.query(User).limit(limit).all()
    
    def delete(self, user_id: str) -> bool:
        """Delete a user."""
        user = self.get_by_id(user_id)
        if user:
            self.session.delete(user)
            self.session.flush()
            return True
        return False