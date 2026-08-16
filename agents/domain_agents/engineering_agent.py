"""
CV Architect Pro - Engineering & Tech Resume Agent
Specialized agent for technology and engineering resumes.
"""

import os
import json
from typing import Optional, Dict, Any

from ..base_agent import BaseAgent, AgentConfig, AgentResponse


class EngineeringResumeAgent(BaseAgent):
    """
    Specialized agent for engineering and technology resumes.
    
    Expertise:
    - Programming languages and tech stacks
    - Software development methodologies
    - Cloud platforms and DevOps
    - System architecture and design patterns
    - Data science and machine learning
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize the Engineering Resume Agent."""
        
        prompts_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            'prompts', 'system_prompts.json'
        )
        
        with open(prompts_path, 'r') as f:
            prompts = json.load(f)
        
        eng_prompt = prompts.get('engineering_agent', {})
        
        examples_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            'prompts', 'few_shot_examples.json'
        )
        
        with open(examples_path, 'r') as f:
            examples = json.load(f)
        
        config = AgentConfig(
            name="EngineeringResumeAgent",
            domain="Engineering & Technology",
            description="Specializes in software, mechanical, civil, electrical, data science, and DevOps resumes",
            system_prompt=eng_prompt.get('system_prompt', ''),
            temperature=eng_prompt.get('temperature', 0.6),
            max_tokens=eng_prompt.get('max_tokens', 4000),
            few_shot_examples=examples.get('engineering_examples', []),
            domain_keywords=[
                'Python', 'Java', 'JavaScript', 'React', 'Angular', 'Node.js',
                'AWS', 'Azure', 'GCP', 'Docker', 'Kubernetes', 'CI/CD',
                'Git', 'Agile', 'Scrum', 'API', 'microservices', 'full-stack',
                'frontend', 'backend', 'DevOps', 'machine learning', 'AI',
                'data science', 'SQL', 'NoSQL', 'system design', 'architecture',
                'scalability', 'performance', 'testing', 'deployment',
                'software engineer', 'developer', 'architect',
            ],
            domain_certifications=[
                'AWS Certified', 'Azure Certified', 'GCP Certified',
                'Cisco Certified', 'CompTIA', 'PMP', 'CSM', 'CKA',
                'Oracle Certified', 'Microsoft Certified', 'Google Certified',
            ],
            domain_action_verbs=[
                'Developed', 'Architected', 'Optimized', 'Deployed', 'Engineered',
                'Automated', 'Designed', 'Implemented', 'Integrated', 'Migrated',
                'Scaled', 'Refactored', 'Built', 'Launched', 'Led',
                'Reduced', 'Improved', 'Streamlined', 'Accelerated', 'Orchestrated',
            ]
        )
        
        super().__init__(config)
    
    def process_resume(
        self,
        resume_text: str,
        job_description: Optional[str] = None,
        additional_context: Optional[Dict] = None
    ) -> AgentResponse:
        """Process an engineering/tech resume."""
        context = additional_context or {}
        
        user_input = f"""OPTIMIZE THIS TECHNICAL RESUME:
        
        ORIGINAL RESUME:
        {resume_text}
        """
        
        if job_description:
            user_input += f"""
        
        TARGET JOB DESCRIPTION:
        {job_description}
        
        TAILOR THE RESUME TO THIS SPECIFIC ROLE. Match technical keywords."""
        
        if context.get('primary_agent'):
            user_input += f"""
        
        NOTE: This resume was initially processed by {context['primary_agent']} 
        with confidence {context.get('primary_confidence', 'unknown')}. 
        Please provide your engineering domain expertise."""
        
        prompt = self.construct_prompt(user_input, context)
        return self.generate_with_retry(prompt)