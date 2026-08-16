"""
CV Architect Pro - Medical & Healthcare Resume Agent
Specialized agent for healthcare, clinical, and medical research resumes.
"""

import os
import json
from typing import Optional, Dict, Any

from ..base_agent import BaseAgent, AgentConfig, AgentResponse


class MedicalResumeAgent(BaseAgent):
    """
    Specialized agent for medical and healthcare resumes.
    
    Expertise:
    - Clinical terminology and medical abbreviations
    - Healthcare compliance (HIPAA, JCAHO, OSHA)
    - Medical certifications (BLS, ACLS, PALS, specialty boards)
    - Patient care metrics and quality improvement
    - Medical research and publications
    - Electronic Medical Records (EMR/EHR) systems
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize the Medical Resume Agent."""
        
        # Load system prompt
        prompts_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            'prompts',
            'system_prompts.json'
        )
        
        with open(prompts_path, 'r') as f:
            prompts = json.load(f)
        
        medical_prompt = prompts.get('medical_agent', {})
        
        # Load few-shot examples
        examples_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            'prompts',
            'few_shot_examples.json'
        )
        
        with open(examples_path, 'r') as f:
            examples = json.load(f)
        
        config = AgentConfig(
            name="MedicalResumeAgent",
            domain="Medical & Healthcare",
            description="Specializes in healthcare, clinical, medical research, nursing, and pharmaceutical resumes",
            system_prompt=medical_prompt.get('system_prompt', ''),
            temperature=medical_prompt.get('temperature', 0.6),
            max_tokens=medical_prompt.get('max_tokens', 4000),
            few_shot_examples=examples.get('medical_examples', []),
            domain_keywords=[
                'patient care', 'clinical', 'diagnosis', 'treatment', 'healthcare',
                'medical', 'surgical', 'therapeutic', 'rehabilitation', 'pharmaceutical',
                'HIPAA', 'EMR', 'EHR', 'inpatient', 'outpatient', 'ICU',
                'emergency', 'primary care', 'specialist', 'board certified',
                'fellowship', 'residency', 'rounds', 'multidisciplinary',
                'evidence-based', 'quality improvement', 'patient safety',
                'infection control', 'clinical trials', 'research', 'publications',
                'nursing', 'physician', 'surgeon', 'pharmacist', 'therapist',
                'BLS', 'ACLS', 'PALS', 'NCLEX', 'USMLE', 'compliance',
            ],
            domain_certifications=[
                'BLS', 'ACLS', 'PALS', 'NRP', 'TNCC', 'CCRN', 'CEN',
                'NCLEX-RN', 'USMLE', 'COMLEX', 'Board Certified',
                'HIPAA Compliance', 'OSHA', 'JCAHO',
            ],
            domain_action_verbs=[
                'Diagnosed', 'Treated', 'Managed', 'Administered', 'Monitored',
                'Assessed', 'Evaluated', 'Coordinated', 'Implemented', 'Improved',
                'Reduced', 'Prevented', 'Educated', 'Mentored', 'Supervised',
                'Documented', 'Prescribed', 'Performed', 'Assisted', 'Facilitated',
            ]
        )
        
        super().__init__(config)
    
    def process_resume(
        self, 
        resume_text: str, 
        job_description: Optional[str] = None,
        additional_context: Optional[Dict] = None
    ) -> AgentResponse:
        """
        Process a medical/healthcare resume.
        
        Args:
            resume_text: The resume text to process
            job_description: Optional job description for tailoring
            additional_context: Optional additional context
            
        Returns:
            AgentResponse with optimized medical resume
        """
        context = additional_context or {}
        
        user_input = f"""OPTIMIZE THIS MEDICAL RESUME:
        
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
        Please provide your medical domain expertise."""
        
        prompt = self.construct_prompt(user_input, context)
        return self.generate_with_retry(prompt)