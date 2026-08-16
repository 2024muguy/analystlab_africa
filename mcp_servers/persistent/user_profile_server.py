"""
CV Architect Pro - User Profile Server
Persistent MCP server for managing user profiles, preferences, and history.

Handles:
- User profile CRUD operations
- Preference management
- Resume version history
- Usage statistics
- Session persistence
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import hashlib

logger = logging.getLogger(__name__)


@dataclass
class UserProfile:
    """User profile with preferences and history."""
    user_id: str
    name: Optional[str] = None
    email: Optional[str] = None
    preferences: Dict[str, Any] = field(default_factory=dict)
    resume_history: List[Dict[str, Any]] = field(default_factory=list)
    cover_letter_history: List[Dict[str, Any]] = field(default_factory=list)
    total_generations: int = 0
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_active_at: str = field(default_factory=lambda: datetime.now().isoformat())


class UserProfileServer:
    """
    Persistent MCP server for user profile management.
    
    Maintains user preferences, generation history,
    and usage statistics across sessions.
    """
    
    def __init__(self, storage_path: Optional[str] = None):
        """Initialize the User Profile Server."""
        self.storage_path = storage_path or os.path.join(
            os.path.dirname(__file__), '..', '..', 'data', 'users.json'
        )
        self.profiles: Dict[str, UserProfile] = {}
        self._load_profiles()
    
    def _load_profiles(self):
        """Load user profiles from storage."""
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r') as f:
                    data = json.load(f)
                
                for profile_data in data.get('profiles', []):
                    profile = UserProfile(**profile_data)
                    self.profiles[profile.user_id] = profile
                
                logger.info(f"Loaded {len(self.profiles)} user profiles")
            except Exception as e:
                logger.error(f"Failed to load user profiles: {e}")
    
    def _save_profiles(self):
        """Save user profiles to storage."""
        os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
        
        data = {
            'profiles': [
                {
                    'user_id': p.user_id,
                    'name': p.name,
                    'email': p.email,
                    'preferences': p.preferences,
                    'resume_history': p.resume_history[-50:],  # Keep last 50
                    'cover_letter_history': p.cover_letter_history[-50:],
                    'total_generations': p.total_generations,
                    'created_at': p.created_at,
                    'last_active_at': p.last_active_at,
                }
                for p in self.profiles.values()
            ],
            'updated_at': datetime.now().isoformat(),
        }
        
        with open(self.storage_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def get_or_create_profile(
        self, user_id: Optional[str] = None, email: Optional[str] = None
    ) -> UserProfile:
        """Get existing profile or create a new one."""
        # Try to find by email first
        if email:
            for profile in self.profiles.values():
                if profile.email == email:
                    profile.last_active_at = datetime.now().isoformat()
                    self._save_profiles()
                    return profile
        
        # Try to find by user_id
        if user_id and user_id in self.profiles:
            profile = self.profiles[user_id]
            profile.last_active_at = datetime.now().isoformat()
            self._save_profiles()
            return profile
        
        # Create new profile
        new_id = user_id or hashlib.md5(
            f"{email or 'anonymous'}{datetime.now().isoformat()}".encode()
        ).hexdigest()[:12]
        
        profile = UserProfile(
            user_id=new_id,
            email=email,
            preferences={
                'default_template': 'basic',
                'default_language': 'en',
                'auto_approve': False,
                'stream_responses': True,
            },
        )
        
        self.profiles[new_id] = profile
        self._save_profiles()
        
        return profile
    
    def update_preferences(self, user_id: str, preferences: Dict[str, Any]):
        """Update user preferences."""
        if user_id in self.profiles:
            self.profiles[user_id].preferences.update(preferences)
            self.profiles[user_id].last_active_at = datetime.now().isoformat()
            self._save_profiles()
    
    def add_to_history(
        self, user_id: str, entry: Dict[str, Any], entry_type: str = 'resume'
    ):
        """Add an entry to user's generation history."""
        if user_id in self.profiles:
            entry['timestamp'] = datetime.now().isoformat()
            
            if entry_type == 'resume':
                self.profiles[user_id].resume_history.append(entry)
                # Keep only last 50
                if len(self.profiles[user_id].resume_history) > 50:
                    self.profiles[user_id].resume_history = \
                        self.profiles[user_id].resume_history[-50:]
            elif entry_type == 'cover_letter':
                self.profiles[user_id].cover_letter_history.append(entry)
                if len(self.profiles[user_id].cover_letter_history) > 50:
                    self.profiles[user_id].cover_letter_history = \
                        self.profiles[user_id].cover_letter_history[-50:]
            
            self.profiles[user_id].total_generations += 1
            self.profiles[user_id].last_active_at = datetime.now().isoformat()
            self._save_profiles()
    
    def get_history(
        self, user_id: str, entry_type: str = 'resume', limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Get user's generation history."""
        if user_id in self.profiles:
            if entry_type == 'resume':
                history = self.profiles[user_id].resume_history
            else:
                history = self.profiles[user_id].cover_letter_history
            
            return history[-limit:]
        return []
    
    def get_stats(self, user_id: str) -> Dict[str, Any]:
        """Get user statistics."""
        if user_id in self.profiles:
            profile = self.profiles[user_id]
            return {
                'total_generations': profile.total_generations,
                'resume_count': len(profile.resume_history),
                'cover_letter_count': len(profile.cover_letter_history),
                'member_since': profile.created_at,
                'last_active': profile.last_active_at,
            }
        return {}
    
    def delete_profile(self, user_id: str):
        """Delete a user profile."""
        if user_id in self.profiles:
            del self.profiles[user_id]
            self._save_profiles()
            logger.info(f"Deleted profile: {user_id}")