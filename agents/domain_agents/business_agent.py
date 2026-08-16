"""
CV Architect Pro - Business & Finance Resume Agent
Specialized agent for business, finance, and management resumes.
"""

import os
import json
from typing import Optional, Dict, Any

from ..base_agent import BaseAgent, AgentConfig, AgentResponse


class BusinessResumeAgent(BaseAgent):
    """
    Specialized agent for business and finance resumes.
    
    Expertise:
    - Financial analysis and modeling
    - P&L management and budgeting
    - Strategic planning and execution
    - Sales and business development
    - Marketing strategy and analytics
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize the Business Resume Agent."""
        
        prompts_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            'prompts', 'system_prompts.json'
        )
        
        with open(prompts_path, 'r') as f:
            prompts = json.load(f)
        
        business_prompt = prompts.get('business_agent', {})
        
        examples_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            'prompts', 'few_shot_examples.json'
        )
        
        with open(examples_path, 'r') as f:
            examples = json.load(f)
        
        config = AgentConfig(
            name="BusinessResumeAgent",
            domain="Business & Finance",
            description="Specializes in finance, consulting, marketing, management, sales, and operations resumes",
            system_prompt=business_prompt.get('system_prompt', ''),
            temperature=business_prompt.get('temperature', 0.6),
            max_tokens=business_prompt.get('max_tokens', 4000),
            few_shot_examples=examples.get('business_examples', []),
            domain_keywords=[
                'revenue growth', 'P&L', 'ROI', 'strategic planning',
                'business development', 'stakeholder management', 'financial analysis',
                'budgeting', 'forecasting', 'market analysis', 'competitive analysis',
                'sales strategy', 'marketing', 'operations', 'supply chain',
                'consulting', 'M&A', 'due diligence', 'portfolio management',
                'risk management', 'compliance', 'KPI', 'OKR', 'EBITDA', 'CAGR',
                'market share', 'customer acquisition', 'management', 'director',
            ],
            domain_certifications=[
                'MBA', 'CFA', 'CPA', 'PMP', 'Six Sigma', 'Scrum Master',
                'Series 7', 'Series 63', 'FRM', 'CMA',
            ],
            domain_action_verbs=[
                'Drove', 'Grew', 'Optimized', 'Managed', 'Negotiated',
                'Launched', 'Generated', 'Increased', 'Reduced', 'Spearheaded',
                'Directed', 'Oversaw', 'Transformed', 'Accelerated', 'Captured',
                'Expanded', 'Streamlined', 'Restructured', 'Consolidated', 'Maximized',
            ]
        )
        
        super().__init__(config)
    
    def process_resume(
        self,
        resume_text: str,
        job_description: Optional[str] = None,
        additional_context: Optional[Dict] = None
    ) -> AgentResponse:
        """Process a business/finance resume."""
        context = additional_context or {}
        
        user_input = f"""OPTIMIZE THIS BUSINESS RESUME:
        
        ORIGINAL RESUME:
        {resume_text}
        """
        
        if job_description:
            user_input += f"""
        
        TARGET JOB DESCRIPTION:
        {job_description}
        
        TAILOR THE RESUME WITH QUANTIFIABLE BUSINESS METRICS."""
        
        if context.get('primary_agent'):
            user_input += f"""
        
        NOTE: This resume was initially processed by {context['primary_agent']} 
        with confidence {context.get('primary_confidence', 'unknown')}. 
        Please provide your business domain expertise."""
        
        prompt = self.construct_prompt(user_input, context)
        return self.generate_with_retry(prompt)