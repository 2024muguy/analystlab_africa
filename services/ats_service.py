"""
CV Architect Pro - ATS Service
Orchestrates ATS compatibility scoring and analysis.
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime

from mcp_servers.stateless.ats_scorer import ATSScoringServer
from agents.refinement_agents.ats_scoring_agent import ATSScoringAgent

logger = logging.getLogger(__name__)


class ATSService:
    """Service for ATS compatibility scoring."""
    
    def __init__(self):
        """Initialize the ATS Service."""
        self.scorer = ATSScoringServer()
        self.agent = ATSScoringAgent()
    
    def score_resume(
        self,
        resume_text: str,
        job_description: str,
        user_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Score resume ATS compatibility.
        
        Args:
            resume_text: Resume content
            job_description: Job description
            user_id: Optional user ID
            
        Returns:
            Dictionary with ATS score and breakdown
        """
        logger.info(f"Scoring ATS compatibility for user={user_id}")
        
        # Computational scoring
        comp_result = self.scorer.score(resume_text, job_description)
        
        # AI-powered scoring
        ai_result = self.agent.score_resume(resume_text, job_description)
        
        return {
            'overall_score': comp_result.overall_score,
            'breakdown': comp_result.breakdown,
            'matched_keywords': comp_result.matched_keywords,
            'missing_keywords': comp_result.missing_keywords,
            'suggestions': comp_result.suggestions,
            'ats_friendly': comp_result.ats_friendly,
            'estimated_ranking': comp_result.estimated_ranking,
            'priority_fixes': ai_result.get('priority_fixes', []),
            'scored_at': datetime.now().isoformat(),
        }