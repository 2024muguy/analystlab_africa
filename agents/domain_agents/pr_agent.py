"""
CV Architect Pro - Public Relations & Media Resume Agent
Specialized agent for communications, media, and PR resumes.
"""

import os
import json
from typing import Optional, Dict, Any

from ..base_agent import BaseAgent, AgentConfig, AgentResponse


class PublicRelationsAgent(BaseAgent):
    """
    Specialized agent for PR and media resumes.
    
    Expertise:
    - Media relations and press strategy
    - Crisis communication management
    - Brand strategy and positioning
    - Content marketing and storytelling
    - Social media strategy
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize the PR & Media Resume Agent."""
        
        prompts_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            'prompts', 'system_prompts.json'
        )
        
        with open(prompts_path, 'r') as f:
            prompts = json.load(f)
        
        pr_prompt = prompts.get('pr_agent', {})
        
        config = AgentConfig(
            name="PublicRelationsAgent",
            domain="Public Relations & Media",
            description="Specializes in communications, media, PR, journalism, and content creation resumes",
            system_prompt=pr_prompt.get('system_prompt', ''),
            temperature=pr_prompt.get('temperature', 0.6),
            max_tokens=pr_prompt.get('max_tokens', 4000),
            few_shot_examples=[],
            domain_keywords=[
                'media relations', 'press releases', 'crisis communication',
                'brand strategy', 'public affairs', 'stakeholder engagement',
                'content strategy', 'social media', 'influencer marketing',
                'SEO', 'SEM', 'analytics', 'campaigns', 'earned media',
                'paid media', 'owned media', 'journalism', 'editing',
                'speech writing', 'executive communications', 'event management',
                'media training', 'messaging', 'positioning', 'reputation management',
            ],
            domain_certifications=[
                'APR', 'CMP', 'Google Analytics', 'HubSpot', 'Hootsuite',
                'Facebook Blueprint', 'PRSA',
            ],
            domain_action_verbs=[
                'Pitched', 'Secured', 'Managed', 'Launched', 'Generated',
                'Amplified', 'Curated', 'Produced', 'Directed', 'Orchestrated',
                'Elevated', 'Transformed', 'Cultivated', 'Engaged', 'Messaged',
                'Positioned', 'Promoted', 'Publicized', 'Strategized', 'Wrote',
            ]
        )
        
        super().__init__(config)
    
    def process_resume(
        self,
        resume_text: str,
        job_description: Optional[str] = None,
        additional_context: Optional[Dict] = None
    ) -> AgentResponse:
        """Process a PR/media resume."""
        context = additional_context or {}
        
        user_input = f"""OPTIMIZE THIS PR/MEDIA RESUME:
        
        ORIGINAL RESUME:
        {resume_text}
        """
        
        if job_description:
            user_input += f"""
        
        TARGET JOB DESCRIPTION:
        {job_description}
        
        TAILOR WITH CAMPAIGN METRICS AND MEDIA PLACEMENTS."""
        
        if context.get('primary_agent'):
            user_input += f"""
        
        NOTE: This resume was initially processed by {context['primary_agent']} 
        with confidence {context.get('primary_confidence', 'unknown')}. 
        Please provide your PR domain expertise."""
        
        prompt = self.construct_prompt(user_input, context)
        return self.generate_with_retry(prompt)