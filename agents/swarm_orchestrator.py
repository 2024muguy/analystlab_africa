"""
CV Architect Pro - Swarm Orchestrator
Implements the Swarm Pattern for dynamic agent handoff and collaboration.

The Swarm Orchestrator manages a pool of specialized domain agents,
routes tasks to the most appropriate agent, and enables collaborative
handoffs between agents when complex tasks span multiple domains.
"""

import os
import json
import logging
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime

from .base_agent import BaseAgent, AgentConfig, AgentResponse
from .domain_agents.medical_agent import MedicalResumeAgent
from .domain_agents.legal_agent import LegalResumeAgent
from .domain_agents.engineering_agent import EngineeringResumeAgent
from .domain_agents.business_agent import BusinessResumeAgent
from .domain_agents.pr_agent import PublicRelationsAgent
from .domain_agents.academic_agent import AcademicResumeAgent
from .domain_agents.general_agent import GeneralResumeAgent

logger = logging.getLogger(__name__)


@dataclass
class SwarmTask:
    """A task to be processed by the Swarm."""
    task_id: str
    task_type: str  # 'resume_tailoring', 'cover_letter', 'skills_gap', 'ats_scoring'
    user_input: str
    job_description: Optional[str] = None
    additional_context: Optional[Dict] = None
    detected_domain: Optional[str] = None
    domain_confidence: float = 0.0
    assigned_agent: Optional[str] = None
    handoff_history: List[str] = field(default_factory=list)
    result: Optional[AgentResponse] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    completed_at: Optional[str] = None
    status: str = 'pending'  # 'pending', 'processing', 'completed', 'failed'


@dataclass
class SwarmResult:
    """Result from the Swarm processing."""
    task_id: str
    success: bool
    final_agent: str
    content: str
    confidence_score: float
    handoff_chain: List[str]
    processing_time: float
    metadata: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None


class SwarmOrchestrator:
    """
    Implements the Swarm Pattern for multi-agent collaboration.
    
    The Swarm pattern enables:
    - Dynamic agent selection based on domain analysis
    - Autonomous handoffs between specialized agents
    - Shared context across agent interactions
    - Collaborative problem-solving for complex tasks
    - Fallback to general agent when specialized agents are uncertain
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the Swarm Orchestrator with all domain agents.
        
        Args:
            api_key: Optional API key override
        """
        self.api_key = api_key or self._get_api_key()
        
        # Initialize all domain agents
        self.agents: Dict[str, BaseAgent] = {}
        self._initialize_agents()
        
        # Agent capability matrix
        self.agent_capabilities = {
            'MedicalResumeAgent': {
                'keywords': ['medical', 'healthcare', 'clinical', 'hospital', 'patient',
                            'nurse', 'doctor', 'physician', 'surgery', 'pharmacy',
                            'dentist', 'veterinary', 'therapy', 'radiology', 'pathology'],
                'certifications': ['BLS', 'ACLS', 'PALS', 'HIPAA', 'NCLEX', 'USMLE',
                                  'board certified', 'registered nurse', 'MD', 'DO', 'RN'],
                'job_titles': ['doctor', 'nurse', 'physician', 'surgeon', 'pharmacist',
                              'therapist', 'dentist', 'veterinarian', 'radiologist'],
            },
            'LegalResumeAgent': {
                'keywords': ['law', 'legal', 'attorney', 'litigation', 'corporate law',
                            'contract', 'compliance', 'intellectual property', 'counsel',
                            'paralegal', 'law firm', 'court', 'bar admission', 'JD'],
                'certifications': ['bar admission', 'JD', 'LLM', 'Esq.', 'LSAT'],
                'job_titles': ['attorney', 'lawyer', 'paralegal', 'counsel', 'judge',
                              'legal assistant', 'compliance officer', 'contract specialist'],
            },
            'EngineeringResumeAgent': {
                'keywords': ['software', 'engineer', 'developer', 'programming', 'python',
                            'java', 'javascript', 'AWS', 'cloud', 'DevOps', 'API',
                            'database', 'algorithm', 'system design', 'agile', 'scrum',
                            'machine learning', 'data science', 'AI', 'full stack'],
                'certifications': ['AWS', 'Azure', 'GCP', 'Cisco', 'CompTIA', 'PMP',
                                  'Scrum Master', 'Oracle', 'Microsoft', 'Google'],
                'job_titles': ['software engineer', 'developer', 'architect', 'DevOps',
                              'data scientist', 'ML engineer', 'CTO', 'IT manager'],
            },
            'BusinessResumeAgent': {
                'keywords': ['business', 'finance', 'marketing', 'sales', 'management',
                            'consulting', 'strategy', 'operations', 'analysis', 'budget',
                            'revenue', 'ROI', 'P&L', 'stakeholder', 'forecast'],
                'certifications': ['MBA', 'CFA', 'CPA', 'PMP', 'Six Sigma', 'Scrum'],
                'job_titles': ['manager', 'director', 'VP', 'CEO', 'CFO', 'consultant',
                              'analyst', 'marketing', 'sales', 'operations', 'product'],
            },
            'PublicRelationsAgent': {
                'keywords': ['public relations', 'media', 'communications', 'journalism',
                            'PR', 'press', 'content', 'social media', 'brand', 'messaging',
                            'campaign', 'editor', 'writer', 'reporter', 'broadcast'],
                'certifications': ['APR', 'CMP', 'Google Analytics', 'HubSpot'],
                'job_titles': ['PR specialist', 'communications manager', 'journalist',
                              'editor', 'content writer', 'social media manager', 'spokesperson'],
            },
            'AcademicResumeAgent': {
                'keywords': ['research', 'professor', 'teaching', 'PhD', 'university',
                            'publication', 'grant', 'academic', 'scholar', 'faculty',
                            'dissertation', 'postdoctoral', 'lecturer', 'curriculum'],
                'certifications': ['PhD', 'EdD', 'MD-PhD', 'postdoctoral', 'fellowship'],
                'job_titles': ['professor', 'researcher', 'lecturer', 'postdoctoral',
                              'scientist', 'scholar', 'faculty', 'dean', 'teacher'],
            },
        }
        
        logger.info(f"SwarmOrchestrator initialized with {len(self.agents)} agents")
    
    def _get_api_key(self) -> Optional[str]:
        """Get API key from environment."""
        key_names = ["GEMINI_API_KEY", "GOOGLE_API_KEY", "GEMINI_KEY", "GOOGLE_GEMINI_API_KEY"]
        for key_name in key_names:
            api_key = os.getenv(key_name)
            if api_key and "your-" not in api_key.lower():
                return api_key
        return None
    
    def _initialize_agents(self):
        """Initialize all domain-specialized agents."""
        agent_classes = {
            'MedicalResumeAgent': MedicalResumeAgent,
            'LegalResumeAgent': LegalResumeAgent,
            'EngineeringResumeAgent': EngineeringResumeAgent,
            'BusinessResumeAgent': BusinessResumeAgent,
            'PublicRelationsAgent': PublicRelationsAgent,
            'AcademicResumeAgent': AcademicResumeAgent,
            'GeneralResumeAgent': GeneralResumeAgent,
        }
        
        for agent_name, agent_class in agent_classes.items():
            try:
                agent = agent_class()
                self.agents[agent_name] = agent
                logger.info(f"Agent '{agent_name}' initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize '{agent_name}': {e}")
        
        # Ensure GeneralResumeAgent is always available as fallback
        if 'GeneralResumeAgent' not in self.agents:
            self.agents['GeneralResumeAgent'] = GeneralResumeAgent()
    
    def detect_domain(self, text: str, job_description: Optional[str] = None) -> Tuple[str, float, Dict[str, float]]:
        """
        Detect the most appropriate domain for the given text.
        
        Uses keyword matching, job title analysis, and certification detection
        to determine the best domain agent for processing.
        
        Args:
            text: Resume or job description text
            job_description: Optional job description for additional context
            
        Returns:
            Tuple of (domain_name, confidence_score, all_scores_dict)
        """
        combined_text = text.lower()
        if job_description:
            combined_text += " " + job_description.lower()
        
        scores = {}
        
        for agent_name, capabilities in self.agent_capabilities.items():
            if agent_name == 'GeneralResumeAgent':
                continue
            
            score = 0.0
            
            # Keyword matching (60% weight)
            keyword_matches = sum(1 for kw in capabilities['keywords'] if kw in combined_text)
            keyword_score = min(keyword_matches / 5.0, 1.0) * 0.6
            score += keyword_score
            
            # Certification matching (20% weight)
            cert_matches = sum(1 for cert in capabilities['certifications'] if cert.lower() in combined_text)
            cert_score = min(cert_matches / 2.0, 1.0) * 0.2
            score += cert_score
            
            # Job title matching (20% weight)
            title_matches = sum(1 for title in capabilities['job_titles'] if title in combined_text)
            title_score = min(title_matches / 2.0, 1.0) * 0.2
            score += title_score
            
            scores[agent_name] = score
        
        # Find the best match
        if scores:
            best_agent = max(scores, key=scores.get)
            best_score = scores[best_agent]
            
            # Apply threshold - if best score is too low, use General
            if best_score < 0.15:
                return 'GeneralResumeAgent', 0.3, scores
            
            return best_agent, min(best_score, 1.0), scores
        
        return 'GeneralResumeAgent', 0.5, scores
    
    def process_resume(
        self,
        resume_text: str,
        job_description: Optional[str] = None,
        force_domain: Optional[str] = None
    ) -> SwarmResult:
        """
        Process a resume through the Swarm.
        
        Args:
            resume_text: The resume text to process
            job_description: Optional job description for tailoring
            force_domain: Optional domain override (skips detection)
            
        Returns:
            SwarmResult with processed content
        """
        import time
        start_time = time.time()
        
        task_id = f"TASK-{datetime.now().strftime('%Y%m%d%H%M%S')}-{hash(resume_text)%10000:04d}"
        handoff_chain = []
        
        try:
            # Step 1: Detect domain
            if force_domain:
                detected_agent = force_domain
                confidence = 1.0
                all_scores = {}
            else:
                detected_agent, confidence, all_scores = self.detect_domain(resume_text, job_description)
            
            logger.info(f"Task {task_id}: Detected domain = {detected_agent} (confidence: {confidence:.2f})")
            handoff_chain.append(detected_agent)
            
            # Step 2: Get the primary agent
            primary_agent = self.agents.get(detected_agent, self.agents['GeneralResumeAgent'])
            
            # Step 3: Process with primary agent
            primary_response = primary_agent.process_resume(resume_text, job_description)
            
            if primary_response.success and primary_response.confidence_score >= 0.7:
                # Good result from primary agent
                processing_time = time.time() - start_time
                
                return SwarmResult(
                    task_id=task_id,
                    success=True,
                    final_agent=detected_agent,
                    content=primary_response.content,
                    confidence_score=primary_response.confidence_score,
                    handoff_chain=handoff_chain,
                    processing_time=processing_time,
                    metadata={
                        'domain_scores': all_scores,
                        'detection_confidence': confidence,
                        'tokens_used': primary_response.tokens_used,
                    }
                )
            
            # Step 4: If primary agent confidence is low, try handoff to General
            logger.info(f"Task {task_id}: Primary agent confidence low ({primary_response.confidence_score:.2f}), handing off to General")
            
            general_agent = self.agents['GeneralResumeAgent']
            handoff_context = {
                'primary_agent': detected_agent,
                'primary_confidence': primary_response.confidence_score,
                'primary_content': primary_response.content,
                'reason_for_handoff': 'Low confidence from primary agent',
            }
            
            general_response = general_agent.process_resume(
                resume_text, 
                job_description,
                additional_context=handoff_context
            )
            
            handoff_chain.append('GeneralResumeAgent')
            processing_time = time.time() - start_time
            
            return SwarmResult(
                task_id=task_id,
                success=general_response.success,
                final_agent='GeneralResumeAgent',
                content=general_response.content,
                confidence_score=general_response.confidence_score,
                handoff_chain=handoff_chain,
                processing_time=processing_time,
                metadata={
                    'domain_scores': all_scores,
                    'detection_confidence': confidence,
                    'primary_agent': detected_agent,
                    'handoff_reason': 'Low primary confidence',
                }
            )
            
        except Exception as e:
            logger.error(f"Task {task_id}: Processing failed: {e}")
            processing_time = time.time() - start_time
            
            return SwarmResult(
                task_id=task_id,
                success=False,
                final_agent=handoff_chain[-1] if handoff_chain else 'Unknown',
                content="",
                confidence_score=0.0,
                handoff_chain=handoff_chain,
                processing_time=processing_time,
                error=str(e)
            )
    
    def generate_cover_letter(
        self,
        resume_text: str,
        job_description: str,
        tone: str = "Professional",
        force_domain: Optional[str] = None
    ) -> SwarmResult:
        """
        Generate a cover letter using domain-specific agent.
        
        Args:
            resume_text: The candidate's resume
            job_description: Target job description
            tone: Desired tone (Professional, Enthusiastic, Balanced, Creative)
            force_domain: Optional domain override
            
        Returns:
            SwarmResult with cover letter content
        """
        import time
        start_time = time.time()
        task_id = f"COVER-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        handoff_chain = []
        
        try:
            # Detect domain from job description
            if force_domain:
                detected_agent = force_domain
            else:
                detected_agent, confidence, _ = self.detect_domain(job_description, resume_text)
            
            handoff_chain.append(detected_agent)
            agent = self.agents.get(detected_agent, self.agents['GeneralResumeAgent'])
            
            # Construct cover letter prompt
            prompt = agent.construct_prompt(
                f"""Generate a {tone.lower()} cover letter for the following job application.
                
                JOB DESCRIPTION:
                {job_description}
                
                CANDIDATE RESUME:
                {resume_text}
                
                TONE: {tone}
                
                INSTRUCTIONS:
                1. Address the hiring manager appropriately
                2. Express genuine enthusiasm for the role and company
                3. Highlight 2-3 specific achievements that match job requirements
                4. Connect candidate's experience to the company's needs
                5. Close with a professional call to action
                6. Keep the letter to one page (300-400 words)
                
                Return the complete cover letter, ready to send.""",
                additional_context={'task': 'cover_letter_generation', 'tone': tone}
            )
            
            response = agent.generate(prompt)
            processing_time = time.time() - start_time
            
            return SwarmResult(
                task_id=task_id,
                success=response.success,
                final_agent=detected_agent,
                content=response.content,
                confidence_score=response.confidence_score,
                handoff_chain=handoff_chain,
                processing_time=processing_time,
                error=response.error_message if not response.success else None,
            )
            
        except Exception as e:
            logger.error(f"Cover letter generation failed: {e}")
            processing_time = time.time() - start_time
            
            return SwarmResult(
                task_id=task_id,
                success=False,
                final_agent=handoff_chain[-1] if handoff_chain else 'Unknown',
                content="",
                confidence_score=0.0,
                handoff_chain=handoff_chain,
                processing_time=processing_time,
                error=str(e)
            )
    
    def analyze_skills_gap(
        self,
        resume_text: str,
        job_description: str,
        force_domain: Optional[str] = None
    ) -> SwarmResult:
        """
        Analyze skills gap between resume and job description.
        
        Args:
            resume_text: Candidate's resume
            job_description: Target job description
            force_domain: Optional domain override
            
        Returns:
            SwarmResult with skills gap analysis
        """
        import time
        start_time = time.time()
        task_id = f"GAP-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        handoff_chain = []
        
        try:
            if force_domain:
                detected_agent = force_domain
            else:
                detected_agent, confidence, _ = self.detect_domain(job_description, resume_text)
            
            handoff_chain.append(detected_agent)
            agent = self.agents.get(detected_agent, self.agents['GeneralResumeAgent'])
            
            prompt = agent.construct_prompt(
                f"""Analyze the skills gap between this candidate and the job requirements.
                
                JOB DESCRIPTION:
                {job_description}
                
                CANDIDATE RESUME:
                {resume_text}
                
                PROVIDE:
                1. Skills the candidate HAS that match the job (✅ Match)
                2. Skills or experience the candidate is MISSING (❌ Gap)
                3. Transferable skills that could apply (🔄 Transferable)
                4. Estimated match percentage
                5. Actionable recommendations to bridge gaps (courses, certifications, projects)
                6. Timeline estimate to become competitive
                
                Format clearly with sections and bullet points.""",
                additional_context={'task': 'skills_gap_analysis'}
            )
            
            response = agent.generate(prompt)
            processing_time = time.time() - start_time
            
            return SwarmResult(
                task_id=task_id,
                success=response.success,
                final_agent=detected_agent,
                content=response.content,
                confidence_score=response.confidence_score,
                handoff_chain=handoff_chain,
                processing_time=processing_time,
                error=response.error_message if not response.success else None,
            )
            
        except Exception as e:
            logger.error(f"Skills gap analysis failed: {e}")
            processing_time = time.time() - start_time
            
            return SwarmResult(
                task_id=task_id,
                success=False,
                final_agent=handoff_chain[-1] if handoff_chain else 'Unknown',
                content="",
                confidence_score=0.0,
                handoff_chain=handoff_chain,
                processing_time=processing_time,
                error=str(e)
            )
    
    def score_ats(
        self,
        resume_text: str,
        job_description: str
    ) -> SwarmResult:
        """
        Score resume against job description for ATS compatibility.
        
        Args:
            resume_text: Candidate's resume
            job_description: Target job description
            
        Returns:
            SwarmResult with ATS score and breakdown
        """
        import time
        start_time = time.time()
        task_id = f"ATS-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        try:
            # Use General agent for ATS scoring (format-agnostic)
            agent = self.agents['GeneralResumeAgent']
            
            # Load ATS scorer prompt
            import json
            prompts_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                'prompts',
                'system_prompts.json'
            )
            
            with open(prompts_path, 'r') as f:
                prompts = json.load(f)
            
            ats_prompt_config = prompts.get('ats_scorer', {})
            
            prompt = f"""{ats_prompt_config.get('system_prompt', '')}
            
            RESUME:
            {resume_text}
            
            JOB DESCRIPTION:
            {job_description}
            
            Provide the ATS score and detailed breakdown."""
            
            response = agent.generate(prompt)
            processing_time = time.time() - start_time
            
            # Try to parse JSON from response
            try:
                # Extract JSON from response
                content = response.content
                json_start = content.find('{')
                json_end = content.rfind('}') + 1
                if json_start >= 0 and json_end > json_start:
                    ats_data = json.loads(content[json_start:json_end])
                else:
                    ats_data = {'overall_score': 0, 'raw_response': content}
            except json.JSONDecodeError:
                ats_data = {'overall_score': 0, 'raw_response': response.content}
            
            return SwarmResult(
                task_id=task_id,
                success=response.success,
                final_agent='ATSScoringAgent',
                content=response.content,
                confidence_score=response.confidence_score,
                handoff_chain=['ATSScoringAgent'],
                processing_time=processing_time,
                metadata={'ats_data': ats_data}
            )
            
        except Exception as e:
            logger.error(f"ATS scoring failed: {e}")
            processing_time = time.time() - start_time
            
            return SwarmResult(
                task_id=task_id,
                success=False,
                final_agent='ATSScoringAgent',
                content="",
                confidence_score=0.0,
                handoff_chain=['ATSScoringAgent'],
                processing_time=processing_time,
                error=str(e)
            )
    
    def get_agent_stats(self) -> Dict[str, Any]:
        """Get statistics for all agents in the Swarm."""
        stats = {
            'total_agents': len(self.agents),
            'agents': {},
            'total_calls': 0,
            'total_tokens': 0,
        }
        
        for name, agent in self.agents.items():
            agent_stats = agent.get_stats()
            stats['agents'][name] = agent_stats
            stats['total_calls'] += agent_stats['total_calls']
            stats['total_tokens'] += agent_stats['total_tokens_used']
        
        return stats
    
    def list_agents(self) -> List[Dict[str, str]]:
        """List all available agents with their domains."""
        return [
            {
                'name': name,
                'domain': agent.domain,
                'description': agent.config.description,
            }
            for name, agent in self.agents.items()
        ]
    
    def __repr__(self) -> str:
        return f"<SwarmOrchestrator(agents={len(self.agents)})>"