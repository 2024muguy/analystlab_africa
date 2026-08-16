"""
CV Architect Pro - Resume Service
Orchestrates resume processing through the multi-agent pipeline.
"""

import logging
from typing import Dict, Any, Optional, List
from datetime import datetime

from agents.swarm_orchestrator import SwarmOrchestrator
from agents.graph_pipeline import GraphPipeline, PipelineContext
from agents.workflow_templates import WorkflowTemplates
from mcp_servers.stateless.pdf_parser import PDFParserServer
from mcp_servers.stateless.keyword_extractor import KeywordExtractionServer

logger = logging.getLogger(__name__)


class ResumeService:
    """Service for resume processing and optimization."""
    
    def __init__(self, swarm: Optional[SwarmOrchestrator] = None):
        """Initialize the Resume Service."""
        self.swarm = swarm or SwarmOrchestrator()
        self.pipeline = GraphPipeline(self.swarm)
    
    def process_resume(
        self,
        resume_text: str,
        job_description: Optional[str] = None,
        template: str = 'basic',
        auto_approve: bool = False,
        user_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Process a resume through the complete pipeline.
        
        Args:
            resume_text: Resume content
            job_description: Optional target job description
            template: CV template to apply
            auto_approve: Skip human review if True
            user_id: Optional user ID for tracking
            
        Returns:
            Dictionary with processing results
        """
        logger.info(f"Processing resume for user={user_id}, template={template}")
        
        # Run through pipeline
        context = self.pipeline.process(
            resume_text=resume_text,
            job_description=job_description,
            template=template,
            auto_approve=auto_approve,
        )
        
        # Extract results
        result = {
            'pipeline_id': context.pipeline_id,
            'status': context.current_stage.value,
            'original_resume': resume_text,
            'optimized_resume': context.optimized_content,
            'formatted_resume': context.formatted_output,
            'detected_domain': context.detected_domain,
            'domain_confidence': context.domain_confidence,
            'ats_score': context.ats_score,
            'suggestions': context.optimization_suggestions,
            'template_used': template,
            'warnings': context.warnings,
            'errors': context.errors,
            'processed_at': datetime.now().isoformat(),
        }
        
        return result
    
    def extract_from_pdf(self, file_data: bytes, filename: str) -> Dict[str, Any]:
        """Extract text from uploaded PDF/DOCX file."""
        parsed = PDFParserServer.parse(file_data)
        
        return {
            'success': parsed.success,
            'text': parsed.text,
            'metadata': parsed.metadata,
            'error': parsed.error,
            'filename': filename,
        }
    
    def extract_keywords(self, job_description: str) -> Dict[str, Any]:
        """Extract keywords from a job description."""
        keywords = KeywordExtractionServer.extract(job_description)
        
        return {
            'technical_skills': keywords.technical_skills,
            'soft_skills': keywords.soft_skills,
            'certifications': keywords.certifications,
            'experience_requirements': keywords.experience_requirements,
            'education_requirements': keywords.education_requirements,
            'total_keywords': keywords.total_keywords,
        }
    
    def get_template_recommendation(
        self,
        industry: Optional[str] = None,
        experience_level: Optional[str] = None,
    ) -> str:
        """Get recommended template based on user context."""
        return WorkflowTemplates.recommend_template(industry, experience_level)
    
    def list_templates(self) -> List[Dict[str, Any]]:
        """List all available CV templates."""
        return WorkflowTemplates.list_templates()