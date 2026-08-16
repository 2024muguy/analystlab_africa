"""
CV Architect Pro - Legal Resume Agent
Specialized agent for legal industry resumes.
"""

import os
import json
from typing import Optional, Dict, Any

from ..base_agent import BaseAgent, AgentConfig, AgentResponse


class LegalResumeAgent(BaseAgent):
    """
    Specialized agent for legal industry resumes.
    
    Expertise:
    - Legal terminology and citation formats
    - Practice area specializations
    - Bar admissions and court admissions
    - Billable hours and case management
    - Transactional and litigation experience
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize the Legal Resume Agent."""
        
        prompts_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            'prompts', 'system_prompts.json'
        )
        
        with open(prompts_path, 'r') as f:
            prompts = json.load(f)
        
        legal_prompt = prompts.get('legal_agent', {})
        
        examples_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            'prompts', 'few_shot_examples.json'
        )
        
        with open(examples_path, 'r') as f:
            examples = json.load(f)
        
        config = AgentConfig(
            name="LegalResumeAgent",
            domain="Legal",
            description="Specializes in law firm, corporate legal, paralegal, compliance, and intellectual property resumes",
            system_prompt=legal_prompt.get('system_prompt', ''),
            temperature=legal_prompt.get('temperature', 0.6),
            max_tokens=legal_prompt.get('max_tokens', 4000),
            few_shot_examples=examples.get('legal_examples', []),
            domain_keywords=[
                'litigation', 'corporate law', 'contract', 'compliance',
                'due diligence', 'intellectual property', 'M&A', 'securities',
                'regulatory', 'counsel', 'attorney', 'lawyer', 'JD', 'Esq.',
                'bar admission', 'federal court', 'Supreme Court', 'arbitration',
                'mediation', 'deposition', 'discovery', 'motion practice',
                'trial', 'appellate', 'transactional', 'legal research',
                'Westlaw', 'LexisNexis', 'pro bono', 'billable hours',
                'case management', 'client relations', 'paralegal',
            ],
            domain_certifications=[
                'Bar Admission', 'JD', 'LLM', 'Esq.', 'Patent Bar',
                'Board Certified', 'CIPP', 'CFE',
            ],
            domain_action_verbs=[
                'Litigated', 'Negotiated', 'Drafted', 'Advised', 'Represented',
                'Argued', 'Defended', 'Prosecuted', 'Counseled', 'Structured',
                'Analyzed', 'Resolved', 'Mediated', 'Arbitrated', 'Investigated',
                'Reviewed', 'Prepared', 'Filed', 'Settled', 'Advocated',
            ]
        )
        
        super().__init__(config)
    
    def process_resume(
        self,
        resume_text: str,
        job_description: Optional[str] = None,
        additional_context: Optional[Dict] = None
    ) -> AgentResponse:
        """Process a legal resume."""
        context = additional_context or {}
        
        user_input = f"""OPTIMIZE THIS LEGAL RESUME:
        
        ORIGINAL RESUME:
        {resume_text}
        """
        
        if job_description:
            user_input += f"""
        
        TARGET JOB DESCRIPTION:
        {job_description}
        
        TAILOR THE RESUME TO THIS SPECIFIC ROLE."""
        
        if context.get('primary_agent'):
            user_input += f"""
        
        NOTE: This resume was initially processed by {context['primary_agent']} 
        with confidence {context.get('primary_confidence', 'unknown')}. 
        Please provide your legal domain expertise."""
        
        prompt = self.construct_prompt(user_input, context)
        return self.generate_with_retry(prompt)