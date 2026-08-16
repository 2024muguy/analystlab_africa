"""
CV Architect Pro - Multi-Agent System
Agent package initialization.

Contains:
- Base agent class
- Swarm orchestrator (Swarm Pattern)
- Graph pipeline (Graph Pattern)
- Workflow templates (Workflow Pattern)
- Domain-specialized agents
- Refinement agents
"""

from .base_agent import BaseAgent, AgentConfig, AgentResponse
from .swarm_orchestrator import SwarmOrchestrator
from .graph_pipeline import GraphPipeline
from .workflow_templates import WorkflowTemplates

__all__ = [
    'BaseAgent',
    'AgentConfig',
    'AgentResponse',
    'SwarmOrchestrator',
    'GraphPipeline',
    'WorkflowTemplates',
]

__version__ = '1.0.0'
__author__ = 'AnalystLab Africa'