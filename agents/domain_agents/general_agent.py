"""
CV Architect Pro - General Resume Agent
Fallback agent for any domain not covered by specialized agents.
"""

import os
import json
from typing import Optional, Dict, Any

from ..base_agent import BaseAgent, AgentConfig, AgentResponse


class GeneralResumeAgent(BaseAgent):
    """
    General-purpose resume agent for any industry.
    
    Serves as the fallback when no specialized domain agent matches,
    and handles cross-industry resume optimization.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize the General Resume Agent."""
        
        prompts_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            'prompts', 'system_prompts.json'
        )
        
        with open(prompts_path, 'r') as f:
            prompts = json.load(f)
        
        general_prompt = prompts.get('general_agent', {})
        
        config = AgentConfig(
            name="GeneralResumeAgent",
            domain="General",
            description="Universal resume agent for all industries. Handles cross-industry optimization and serves as fallback.",
            system_prompt=general_prompt.get('system_prompt', ''),
            temperature=general_prompt.get('temperature', 0.6),
            max_tokens=general_prompt.get('max_tokens', 4000),
            few_shot_examples=[],
            domain_keywords=[
                'leadership', 'management', 'communication', 'problem-solving',
                'teamwork', 'project management', 'strategic planning',
                'process improvement', 'customer service', 'operations',
                'analysis', 'reporting', 'budgeting', 'training', 'mentoring',
                'collaboration', 'innovation', 'efficiency', 'quality assurance',
                'compliance', 'safety', 'sustainability', 'diversity', 'inclusion',
            ],
            domain_certifications=[
                'PMP', 'Six Sigma', 'Scrum Master', 'ITIL', 'Google',
                'Microsoft', 'AWS', 'Certified Professional',
            ],
            domain_action_verbs=[
                'Managed', 'Led', 'Developed', 'Implemented', 'Improved',
                'Coordinated', 'Created', 'Established', 'Directed', 'Achieved',
                'Delivered', 'Generated', 'Increased', 'Reduced', 'Streamlined',
                'Optimized', 'Resolved', 'Launched', 'Transformed', 'Built',
            ]
        )
        
        super().__init__(config)
    
    def process_resume(
        self,
        resume_text: str,
        job_description: Optional[str] = None,
        additional_context: Optional[Dict] = None
    ) -> AgentResponse:
        """Process a resume with general optimization."""
        context = additional_context or {}
        
        user_input = f"""OPTIMIZE THIS RESUME:
        
        ORIGINAL RESUME:
        {resume_text}
        """
        
        if job_description:
            user_input += f"""
        
        TARGET JOB DESCRIPTION:
        {job_description}
        
        TAILOR THE RESUME TO THIS ROLE."""
        
        if context.get('primary_agent'):
            user_input += f"""
        
        CONTEXT: This resume was initially analyzed by our {context['primary_agent']} 
        specialist with {context.get('primary_confidence', 'unknown')} confidence.
        Previous content: {context.get('primary_content', 'Not available')}
        
        Please provide comprehensive optimization incorporating the specialist's insights."""
        
        prompt = self.construct_prompt(user_input, context)
        return self.generate_with_retry(prompt)