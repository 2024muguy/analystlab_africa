"""
CV Architect Pro - Academic & Research Resume Agent
Specialized agent for academic, research, and teaching resumes.
"""

import os
import json
from typing import Optional, Dict, Any

from ..base_agent import BaseAgent, AgentConfig, AgentResponse


class AcademicResumeAgent(BaseAgent):
    """
    Specialized agent for academic and research resumes.
    
    Expertise:
    - Academic publishing and citation formats
    - Grant writing and funding acquisition
    - Teaching philosophy and pedagogy
    - Research methodologies
    - Tenure and promotion requirements
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize the Academic Resume Agent."""
        
        prompts_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            'prompts', 'system_prompts.json'
        )
        
        with open(prompts_path, 'r') as f:
            prompts = json.load(f)
        
        academic_prompt = prompts.get('academic_agent', {})
        
        config = AgentConfig(
            name="AcademicResumeAgent",
            domain="Academic & Research",
            description="Specializes in research, teaching, PhD applications, and academic publishing resumes",
            system_prompt=academic_prompt.get('system_prompt', ''),
            temperature=academic_prompt.get('temperature', 0.6),
            max_tokens=academic_prompt.get('max_tokens', 4000),
            few_shot_examples=[],
            domain_keywords=[
                'research', 'publications', 'peer-reviewed', 'journal', 'conference',
                'grant', 'funding', 'NSF', 'NIH', 'teaching', 'pedagogy',
                'curriculum', 'dissertation', 'thesis', 'postdoctoral', 'fellowship',
                'tenure', 'assistant professor', 'associate professor', 'lecturer',
                'adjunct', 'visiting scholar', 'sabbatical', 'academic service',
                'committee', 'mentorship', 'students', 'courses', 'enrollment',
                'impact factor', 'h-index', 'citations', 'ORCID', 'ResearchGate',
                'Google Scholar', 'PhD', 'EdD', 'MD-PhD', 'faculty',
            ],
            domain_certifications=[
                'PhD', 'EdD', 'MD-PhD', 'Postdoctoral Fellowship',
                'Teaching Certificate', 'Research Fellowship',
            ],
            domain_action_verbs=[
                'Researched', 'Published', 'Taught', 'Mentored', 'Investigated',
                'Secured', 'Presented', 'Developed', 'Designed', 'Evaluated',
                'Supervised', 'Reviewed', 'Authored', 'Co-authored', 'Edited',
                'Led', 'Coordinated', 'Established', 'Founded', 'Chaired',
            ]
        )
        
        super().__init__(config)
    
    def process_resume(
        self,
        resume_text: str,
        job_description: Optional[str] = None,
        additional_context: Optional[Dict] = None
    ) -> AgentResponse:
        """Process an academic resume."""
        context = additional_context or {}
        
        user_input = f"""OPTIMIZE THIS ACADEMIC CV:
        
        ORIGINAL CV:
        {resume_text}
        """
        
        if job_description:
            user_input += f"""
        
        TARGET POSITION:
        {job_description}
        
        HIGHLIGHT PUBLICATIONS, GRANTS, AND TEACHING EXPERIENCE."""
        
        if context.get('primary_agent'):
            user_input += f"""
        
        NOTE: This CV was initially processed by {context['primary_agent']} 
        with confidence {context.get('primary_confidence', 'unknown')}. 
        Please provide your academic domain expertise."""
        
        prompt = self.construct_prompt(user_input, context)
        return self.generate_with_retry(prompt)