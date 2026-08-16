"""
CV Architect Pro - Base Agent Class
Foundation class for all specialized agents in the multi-agent system.

Implements the core agent functionality including:
- LLM integration via Google Gemini API
- Prompt construction and management
- Response parsing and validation
- Error handling and fallback logic
- Performance tracking and logging
"""

import os
import json
import time
import logging
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from abc import ABC, abstractmethod

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class AgentResponse:
    """Standardized response from any agent."""
    content: str
    agent_name: str
    confidence_score: float
    tokens_used: int
    processing_time: float
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    success: bool = True
    error_message: Optional[str] = None


@dataclass
class AgentConfig:
    """Configuration for an agent."""
    name: str
    domain: str
    description: str
    system_prompt: str
    temperature: float = 0.7
    max_tokens: int = 4000
    top_p: float = 0.95
    top_k: int = 40
    few_shot_examples: List[Dict] = field(default_factory=list)
    domain_keywords: List[str] = field(default_factory=list)
    domain_certifications: List[str] = field(default_factory=list)
    domain_action_verbs: List[str] = field(default_factory=list)


class BaseAgent(ABC):
    """
    Base class for all agents in the CV Architect Pro system.
    
    Provides common functionality:
    - LLM API integration (Google Gemini)
    - Prompt construction and management
    - Response validation and error handling
    - Performance metrics tracking
    
    All specialized agents inherit from this class.
    """
    
    def __init__(self, config: AgentConfig):
        """
        Initialize the base agent.
        
        Args:
            config: AgentConfig object with agent configuration
        """
        self.config = config
        self.name = config.name
        self.domain = config.domain
        self.logger = logging.getLogger(f"Agent.{self.name}")
        self.call_history: List[AgentResponse] = []
        self.total_tokens_used: int = 0
        self.total_calls: int = 0
        self._initialize_llm()
    
    def _initialize_llm(self):
        """Initialize the Google Gemini LLM client using new google-genai SDK."""
        try:
            from google import genai
            
            # Get API key
            api_key = self._get_api_key()
            if not api_key:
                raise ValueError("Gemini API key not found. Set GEMINI_API_KEY in .env")
            
            # Initialize client
            self.client = genai.Client(api_key=api_key)
            self.model_name = "gemini-3.6-flash"
            
            # Store generation config
            self.generation_config = {
                "temperature": self.config.temperature,
                "top_p": self.config.top_p,
                "max_output_tokens": self.config.max_tokens,
            }
            
            self.logger.info(f"Agent '{self.name}' initialized with Gemini 3.6 Flash (Interactions API)")
            
        except ImportError:
            self.logger.error("google-genai package not installed")
            raise ImportError(
                "Please install google-genai: pip install google-genai"
            )
        except Exception as e:
            self.logger.error(f"Failed to initialize LLM for agent '{self.name}': {e}")
            raise
    
    def _get_api_key(self) -> Optional[str]:
        """Get the Gemini API key from environment variables."""
        key_names = [
            "GEMINI_API_KEY",
            "GOOGLE_API_KEY", 
            "GEMINI_KEY",
            "GOOGLE_GEMINI_API_KEY"
        ]
        
        for key_name in key_names:
            api_key = os.getenv(key_name)
            if api_key and "your-" not in api_key.lower():
                return api_key
        
        return None
    
    def construct_prompt(
        self, 
        user_input: str, 
        additional_context: Optional[Dict] = None,
        include_examples: bool = True
    ) -> str:
        """
        Construct a complete prompt for the agent.
        
        Args:
            user_input: The user's input/resume/job description
            additional_context: Any additional context to include
            include_examples: Whether to include few-shot examples
            
        Returns:
            Complete prompt string
        """
        prompt_parts = []
        
        # System prompt
        prompt_parts.append(f"## SYSTEM INSTRUCTION\n{self.config.system_prompt}")
        
        # Domain context
        prompt_parts.append(f"\n## DOMAIN CONTEXT")
        prompt_parts.append(f"Industry Domain: {self.config.domain}")
        prompt_parts.append(f"Keywords to prioritize: {', '.join(self.config.domain_keywords[:20])}")
        
        # Few-shot examples
        if include_examples and self.config.few_shot_examples:
            prompt_parts.append(f"\n## EXAMPLES")
            for i, example in enumerate(self.config.few_shot_examples[:3], 1):
                prompt_parts.append(f"\nExample {i}:")
                prompt_parts.append(f"Input: {example.get('input', '')}")
                prompt_parts.append(f"Output: {example.get('output', '')}")
        
        # Additional context
        if additional_context:
            prompt_parts.append(f"\n## ADDITIONAL CONTEXT")
            for key, value in additional_context.items():
                prompt_parts.append(f"{key}: {value}")
        
        # User input
        prompt_parts.append(f"\n## USER INPUT")
        prompt_parts.append(user_input)
        
        # Output instruction
        prompt_parts.append(f"\n## INSTRUCTION")
        prompt_parts.append("Provide your response based on the above context and system instruction.")
        prompt_parts.append("Be specific, professional, and domain-appropriate.")
        
        return "\n".join(prompt_parts)
    
    def generate(
        self, 
        prompt: str, 
        stream: bool = False
    ) -> AgentResponse:
        """
        Generate a response from the LLM using Interactions API.
        
        Args:
            prompt: The complete prompt to send
            stream: Whether to stream the response
            
        Returns:
            AgentResponse object with generated content and metadata
        """
        start_time = time.time()
        self.total_calls += 1
        
        try:
            if stream:
                interaction = self.client.interactions.create(
                    model=self.model_name,
                    input=prompt,
                    stream=True,
                )
                full_text = ""
                for event in interaction:
                    if event.event_type == "step.delta" and event.delta:
                        if getattr(event.delta, "type", None) == "text" and getattr(event.delta, "text", None):
                            full_text += event.delta.text
            else:
                interaction = self.client.interactions.create(
                    model=self.model_name,
                    input=prompt,
                )
                full_text = interaction.output_text
            
            processing_time = time.time() - start_time
            
            # Estimate tokens (approximate)
            input_tokens = len(prompt.split()) * 1.3
            output_tokens = len(full_text.split()) * 1.3
            total_tokens = int(input_tokens + output_tokens)
            
            self.total_tokens_used += total_tokens
            
            # Calculate confidence score (heuristic based on response structure)
            confidence = self._calculate_confidence(full_text)
            
            agent_response = AgentResponse(
                content=full_text,
                agent_name=self.name,
                confidence_score=confidence,
                tokens_used=total_tokens,
                processing_time=processing_time,
                metadata={
                    'domain': self.domain,
                    'prompt_length': len(prompt),
                    'response_length': len(full_text),
                    'stream': stream,
                    'call_number': self.total_calls,
                }
            )
            
            self.call_history.append(agent_response)
            self.logger.info(
                f"Agent '{self.name}' generated response: "
                f"{total_tokens} tokens, {processing_time:.2f}s, "
                f"confidence={confidence:.2f}"
            )
            
            return agent_response
            
        except Exception as e:
            processing_time = time.time() - start_time
            self.logger.error(f"Agent '{self.name}' generation failed: {e}")
            
            return AgentResponse(
                content="",
                agent_name=self.name,
                confidence_score=0.0,
                tokens_used=0,
                processing_time=processing_time,
                success=False,
                error_message=str(e)
            )
    
    def generate_with_retry(
        self,
        prompt: str,
        max_retries: int = 3,
        backoff_factor: float = 1.5
    ) -> AgentResponse:
        """
        Generate a response with automatic retry on failure.
        
        Args:
            prompt: The complete prompt to send
            max_retries: Maximum number of retry attempts
            backoff_factor: Exponential backoff multiplier
            
        Returns:
            AgentResponse object
        """
        for attempt in range(max_retries):
            response = self.generate(prompt)
            
            if response.success:
                return response
            
            if attempt < max_retries - 1:
                wait_time = backoff_factor ** attempt
                self.logger.warning(
                    f"Retry {attempt + 1}/{max_retries} for agent '{self.name}' "
                    f"after {wait_time:.1f}s"
                )
                time.sleep(wait_time)
        
        self.logger.error(f"All retries failed for agent '{self.name}'")
        return response  # Return the last failed response
    
    def _calculate_confidence(self, text: str) -> float:
        """
        Calculate a confidence score for the generated text.
        
        This is a heuristic method that checks for:
        - Presence of structured content
        - Appropriate length
        - Domain-specific keywords
        
        Args:
            text: Generated text to evaluate
            
        Returns:
            Confidence score between 0.0 and 1.0
        """
        if not text or len(text) < 50:
            return 0.0
        
        score = 0.5  # Base score
        
        # Length bonus
        if len(text) > 500:
            score += 0.1
        if len(text) > 1000:
            score += 0.1
        
        # Structure bonus (check for sections, bullet points, etc.)
        if "\n" in text:
            score += 0.05
        if "•" in text or "-" in text or "*" in text:
            score += 0.05
        if any(heading in text.lower() for heading in ['summary', 'experience', 'education', 'skills']):
            score += 0.1
        
        # Domain keyword bonus
        keyword_matches = sum(
            1 for keyword in self.config.domain_keywords 
            if keyword.lower() in text.lower()
        )
        keyword_score = min(keyword_matches / 10, 0.1)
        score += keyword_score
        
        return min(score, 1.0)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get agent performance statistics."""
        return {
            'agent_name': self.name,
            'domain': self.domain,
            'total_calls': self.total_calls,
            'total_tokens_used': self.total_tokens_used,
            'average_confidence': (
                sum(r.confidence_score for r in self.call_history) / len(self.call_history)
                if self.call_history else 0
            ),
            'average_processing_time': (
                sum(r.processing_time for r in self.call_history) / len(self.call_history)
                if self.call_history else 0
            ),
            'success_rate': (
                sum(1 for r in self.call_history if r.success) / len(self.call_history)
                if self.call_history else 0
            ),
        }
    
    def clear_history(self):
        """Clear the agent's call history."""
        self.call_history = []
        self.total_tokens_used = 0
        self.total_calls = 0
    
    @abstractmethod
    def process_resume(self, resume_text: str, job_description: Optional[str] = None) -> AgentResponse:
        """
        Process a resume using this agent's domain expertise.
        
        Must be implemented by each specialized agent.
        
        Args:
            resume_text: The resume text to process
            job_description: Optional job description for tailoring
            
        Returns:
            AgentResponse with processed resume
        """
        pass
    
    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(name='{self.name}', domain='{self.domain}')>"
    
    def __str__(self) -> str:
        return f"Agent: {self.name} ({self.domain})"