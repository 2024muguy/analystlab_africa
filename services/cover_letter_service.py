"""
CV Architect Pro - Cover Letter Service
Orchestrates cover letter generation using domain-specific agents.
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime

from agents.swarm_orchestrator import SwarmOrchestrator

logger = logging.getLogger(__name__)


class CoverLetterService:
    """Service for cover letter generation."""
    
    def __init__(self, swarm: Optional[SwarmOrchestrator] = None):
        """Initialize the Cover Letter Service."""
        self.swarm = swarm or SwarmOrchestrator()
    
    def generate(
        self,
        resume_text: str,
        job_description: str,
        tone: str = "Professional",
        force_domain: Optional[str] = None,
        user_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Generate a cover letter.
        
        Args:
            resume_text: Candidate's resume
            job_description: Target job description
            tone: Desired tone (Professional, Enthusiastic, Balanced, Creative)
            force_domain: Optional domain override
            user_id: Optional user ID
            
        Returns:
            Dictionary with cover letter result
        """
        logger.info(f"Generating cover letter for user={user_id}, tone={tone}")
        
        result = self.swarm.generate_cover_letter(
            resume_text=resume_text,
            job_description=job_description,
            tone=tone,
            force_domain=force_domain,
        )
        
        return {
            'success': result.success,
            'content': result.content,
            'domain_used': result.final_agent,
            'confidence': result.confidence_score,
            'tone': tone,
            'generated_at': datetime.now().isoformat(),
            'error': result.error,
        }