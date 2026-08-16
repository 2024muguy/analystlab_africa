"""
CV Architect Pro - Agent Tests
Tests for base agent, domain agents, swarm orchestrator, and graph pipeline.
"""

import os
import sys
import unittest
from unittest.mock import Mock, patch, MagicMock
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestBaseAgent(unittest.TestCase):
    """Test the BaseAgent class functionality."""

    def setUp(self):
        """Set up test fixtures."""
        from agents.base_agent import AgentConfig

        self.config = AgentConfig(
            name="TestAgent",
            domain="Test",
            description="Test agent for unit testing",
            system_prompt="You are a test agent.",
            temperature=0.5,
            max_tokens=1000,
        )

    @patch('agents.base_agent.BaseAgent._initialize_llm')
    def test_agent_initialization(self, mock_init):
        """Test agent is created with correct configuration."""
        from agents.domain_agents.general_agent import GeneralResumeAgent

        agent = GeneralResumeAgent()

        self.assertEqual(agent.name, "GeneralResumeAgent")
        self.assertEqual(agent.domain, "General")

    @patch('agents.base_agent.BaseAgent._initialize_llm')
    def test_construct_prompt(self, mock_init):
        """Test prompt construction with user input."""
        from agents.domain_agents.general_agent import GeneralResumeAgent

        agent = GeneralResumeAgent()
        prompt = agent.construct_prompt("Test resume content")

        self.assertIn("Test resume content", prompt)
        self.assertIn("SYSTEM INSTRUCTION", prompt)

    @patch('agents.base_agent.BaseAgent._initialize_llm')
    def test_construct_prompt_with_context(self, mock_init):
        """Test prompt construction with additional context."""
        from agents.domain_agents.general_agent import GeneralResumeAgent

        agent = GeneralResumeAgent()
        prompt = agent.construct_prompt(
            "Test resume",
            additional_context={"industry": "Technology", "years": "5"}
        )

        self.assertIn("Technology", prompt)
        self.assertIn("5", prompt)

    @patch('agents.base_agent.BaseAgent._initialize_llm')
    def test_calculate_confidence(self, mock_init):
        """Test confidence score calculation."""
        from agents.domain_agents.general_agent import GeneralResumeAgent

        agent = GeneralResumeAgent()

        # Empty text
        score = agent._calculate_confidence("")
        self.assertEqual(score, 0.0)

        # Short text
        score = agent._calculate_confidence("Short")
        self.assertEqual(score, 0.0)

        # Good text with sections
        good_text = """
        Professional Summary
        Experience with Python, Java, and AWS.
        - Developed scalable applications
        - Led team of 5 engineers
        - Increased performance by 40%
        Education: Bachelor's in Computer Science
        """
        score = agent._calculate_confidence(good_text)
        self.assertGreater(score, 0.5)

    @patch('agents.base_agent.BaseAgent._initialize_llm')
    def test_get_stats(self, mock_init):
        """Test agent statistics tracking."""
        from agents.domain_agents.general_agent import GeneralResumeAgent

        agent = GeneralResumeAgent()
        stats = agent.get_stats()

        self.assertEqual(stats['agent_name'], "GeneralResumeAgent")
        self.assertEqual(stats['domain'], "General")
        self.assertEqual(stats['total_calls'], 0)
        self.assertEqual(stats['total_tokens_used'], 0)


class TestDomainAgents(unittest.TestCase):
    """Test domain-specific agents."""

    @patch('agents.domain_agents.medical_agent.MedicalResumeAgent._initialize_llm')
    def test_medical_agent_creation(self, mock_init):
        """Test medical agent initialization."""
        from agents.domain_agents.medical_agent import MedicalResumeAgent

        agent = MedicalResumeAgent()

        self.assertEqual(agent.name, "MedicalResumeAgent")
        self.assertEqual(agent.domain, "Medical & Healthcare")
        self.assertTrue(len(agent.config.domain_keywords) > 0)
        self.assertTrue(len(agent.config.domain_certifications) > 0)

    @patch('agents.domain_agents.legal_agent.LegalResumeAgent._initialize_llm')
    def test_legal_agent_creation(self, mock_init):
        """Test legal agent initialization."""
        from agents.domain_agents.legal_agent import LegalResumeAgent

        agent = LegalResumeAgent()

        self.assertEqual(agent.name, "LegalResumeAgent")
        self.assertEqual(agent.domain, "Legal")
        # Check for keyword containing 'litigation'
        self.assertTrue(any('litigation' in kw for kw in agent.config.domain_keywords))

    @patch('agents.domain_agents.engineering_agent.EngineeringResumeAgent._initialize_llm')
    def test_engineering_agent_creation(self, mock_init):
        """Test engineering agent initialization."""
        from agents.domain_agents.engineering_agent import EngineeringResumeAgent

        agent = EngineeringResumeAgent()

        self.assertEqual(agent.name, "EngineeringResumeAgent")
        self.assertEqual(agent.domain, "Engineering & Technology")
        # Check for Python (case-sensitive in keywords list)
        self.assertTrue(any('python' in kw.lower() for kw in agent.config.domain_keywords))

    @patch('agents.domain_agents.business_agent.BusinessResumeAgent._initialize_llm')
    def test_business_agent_creation(self, mock_init):
        """Test business agent initialization."""
        from agents.domain_agents.business_agent import BusinessResumeAgent

        agent = BusinessResumeAgent()

        self.assertEqual(agent.name, "BusinessResumeAgent")
        self.assertEqual(agent.domain, "Business & Finance")
        # Check for revenue-related keyword
        self.assertTrue(any('revenue' in kw for kw in agent.config.domain_keywords))

    @patch('agents.domain_agents.general_agent.GeneralResumeAgent._initialize_llm')
    def test_general_agent_creation(self, mock_init):
        """Test general agent initialization."""
        from agents.domain_agents.general_agent import GeneralResumeAgent

        agent = GeneralResumeAgent()

        self.assertEqual(agent.name, "GeneralResumeAgent")
        self.assertEqual(agent.domain, "General")

    @patch('agents.domain_agents.academic_agent.AcademicResumeAgent._initialize_llm')
    def test_academic_agent_creation(self, mock_init):
        """Test academic agent initialization."""
        from agents.domain_agents.academic_agent import AcademicResumeAgent

        agent = AcademicResumeAgent()

        self.assertEqual(agent.name, "AcademicResumeAgent")
        self.assertEqual(agent.domain, "Academic & Research")
        self.assertTrue(any('research' in kw for kw in agent.config.domain_keywords))

    @patch('agents.domain_agents.pr_agent.PublicRelationsAgent._initialize_llm')
    def test_pr_agent_creation(self, mock_init):
        """Test PR agent initialization."""
        from agents.domain_agents.pr_agent import PublicRelationsAgent

        agent = PublicRelationsAgent()

        self.assertEqual(agent.name, "PublicRelationsAgent")
        self.assertEqual(agent.domain, "Public Relations & Media")
        # Check for media-related keyword
        self.assertTrue(any('media' in kw for kw in agent.config.domain_keywords))


class TestSwarmOrchestrator(unittest.TestCase):
    """Test the Swarm Orchestrator."""

    def setUp(self):
        """Set up test fixtures with mocked agents."""
        self.mock_api_key = "test-api-key"

    @patch('agents.swarm_orchestrator.SwarmOrchestrator._initialize_agents')
    @patch('agents.swarm_orchestrator.SwarmOrchestrator._get_api_key')
    def test_orchestrator_initialization(self, mock_get_key, mock_init_agents):
        """Test swarm orchestrator creation."""
        from agents.swarm_orchestrator import SwarmOrchestrator

        mock_get_key.return_value = self.mock_api_key

        orchestrator = SwarmOrchestrator()

        self.assertIsNotNone(orchestrator)
        self.assertEqual(orchestrator.api_key, self.mock_api_key)

    @patch('agents.swarm_orchestrator.SwarmOrchestrator._initialize_agents')
    @patch('agents.swarm_orchestrator.SwarmOrchestrator._get_api_key')
    def test_detect_domain_medical(self, mock_get_key, mock_init_agents):
        """Test domain detection for medical resume."""
        from agents.swarm_orchestrator import SwarmOrchestrator

        mock_get_key.return_value = self.mock_api_key
        orchestrator = SwarmOrchestrator()
        orchestrator.agents = {}

        medical_text = """
        Registered Nurse with 5 years of ICU experience.
        BLS and ACLS certified. Patient care and clinical
        documentation using EPIC EMR system.
        """

        domain, confidence, scores = orchestrator.detect_domain(medical_text)

        self.assertIn(domain, ['MedicalResumeAgent', 'GeneralResumeAgent'])

    @patch('agents.swarm_orchestrator.SwarmOrchestrator._initialize_agents')
    @patch('agents.swarm_orchestrator.SwarmOrchestrator._get_api_key')
    def test_detect_domain_engineering(self, mock_get_key, mock_init_agents):
        """Test domain detection for engineering resume."""
        from agents.swarm_orchestrator import SwarmOrchestrator

        mock_get_key.return_value = self.mock_api_key
        orchestrator = SwarmOrchestrator()
        orchestrator.agents = {}

        engineering_text = """
        Senior Software Engineer with expertise in Python,
        AWS, Docker, and Kubernetes. Developed microservices
        architecture serving 1M+ users. Led agile development teams.
        """

        domain, confidence, scores = orchestrator.detect_domain(engineering_text)

        self.assertIn(domain, ['EngineeringResumeAgent', 'GeneralResumeAgent'])

    @patch('agents.swarm_orchestrator.SwarmOrchestrator._initialize_agents')
    @patch('agents.swarm_orchestrator.SwarmOrchestrator._get_api_key')
    def test_detect_domain_legal(self, mock_get_key, mock_init_agents):
        """Test domain detection for legal resume."""
        from agents.swarm_orchestrator import SwarmOrchestrator

        mock_get_key.return_value = self.mock_api_key
        orchestrator = SwarmOrchestrator()
        orchestrator.agents = {}

        legal_text = """
        Corporate Attorney with experience in M&A transactions.
        Admitted to NY Bar. Litigation and contract negotiation
        expertise. JD from Harvard Law School.
        """

        domain, confidence, scores = orchestrator.detect_domain(legal_text)

        self.assertIn(domain, ['LegalResumeAgent', 'GeneralResumeAgent'])

    @patch('agents.swarm_orchestrator.SwarmOrchestrator._initialize_agents')
    @patch('agents.swarm_orchestrator.SwarmOrchestrator._get_api_key')
    def test_list_agents(self, mock_get_key, mock_init_agents):
        """Test listing available agents."""
        from agents.swarm_orchestrator import SwarmOrchestrator

        mock_get_key.return_value = self.mock_api_key
        orchestrator = SwarmOrchestrator()

        agents = orchestrator.list_agents()

        self.assertIsInstance(agents, list)


class TestGraphPipeline(unittest.TestCase):
    """Test the Graph Pipeline."""

    def setUp(self):
        """Set up test fixtures."""
        from agents.graph_pipeline import GraphPipeline

        self.pipeline = GraphPipeline(swarm_orchestrator=None)

    def test_pipeline_initialization(self):
        """Test pipeline creation."""
        from agents.graph_pipeline import GraphPipeline, PipelineStage

        pipeline = GraphPipeline()

        self.assertIsNotNone(pipeline)
        self.assertEqual(len(pipeline.stage_handlers), 8)
        self.assertIn(PipelineStage.INGESTION, pipeline.stage_handlers)
        self.assertIn(PipelineStage.EXPORT, pipeline.stage_handlers)

    def test_pipeline_context_creation(self):
        """Test pipeline context dataclass."""
        from agents.graph_pipeline import PipelineContext

        context = PipelineContext(
            pipeline_id="TEST-001",
            original_resume="Test resume content for pipeline testing.",
            job_description="Software Engineer job description.",
            selected_template="basic",
        )

        self.assertEqual(context.pipeline_id, "TEST-001")
        self.assertEqual(context.selected_template, "basic")
        self.assertEqual(context.current_stage.value, "document_ingestion")
        self.assertIsNone(context.optimized_content)
        self.assertFalse(context.human_approved)

    def test_handle_ingestion_valid(self):
        """Test ingestion stage with valid input."""
        from agents.graph_pipeline import PipelineContext

        context = PipelineContext(
            pipeline_id="TEST-002",
            original_resume="This is a valid resume with sufficient content for testing the ingestion stage. " * 5,
        )

        result = self.pipeline._handle_ingestion(context)

        self.assertIn('cleaned_text', result.extracted_data)
        self.assertIn('word_count', result.extracted_data)
        self.assertGreater(result.extracted_data['word_count'], 0)

    def test_handle_ingestion_too_short(self):
        """Test ingestion stage with input that's too short."""
        from agents.graph_pipeline import PipelineContext

        context = PipelineContext(
            pipeline_id="TEST-003",
            original_resume="Too short",
        )

        with self.assertRaises(ValueError):
            self.pipeline._handle_ingestion(context)

    def test_handle_extraction(self):
        """Test information extraction stage."""
        from agents.graph_pipeline import PipelineContext

        resume_text = """
        John Doe
        john.doe@email.com | (555) 123-4567 | linkedin.com/in/johndoe

        PROFESSIONAL SUMMARY
        Experienced software engineer with Python and AWS expertise.

        EXPERIENCE
        Senior Developer at TechCorp
        - Developed microservices using Python and Docker
        - Led team of 5 engineers

        EDUCATION
        Bachelor of Science in Computer Science

        SKILLS
        Python, Java, AWS, Docker, Kubernetes, Agile, Leadership
        """

        context = PipelineContext(
            pipeline_id="TEST-004",
            original_resume=resume_text,
        )

        context = self.pipeline._handle_ingestion(context)
        result = self.pipeline._handle_extraction(context)

        self.assertIn('email', result.extracted_data)
        self.assertIn('skills', result.extracted_data)
        self.assertIn('sections', result.extracted_data)
        self.assertEqual(result.extracted_data['email'], 'john.doe@email.com')

    def test_handle_classification_no_swarm(self):
        """Test classification without swarm orchestrator."""
        from agents.graph_pipeline import PipelineContext

        context = PipelineContext(
            pipeline_id="TEST-005",
            original_resume="This is a simple test document with neutral content that does not match any specific industry keywords or domain patterns.",
        )

        result = self.pipeline._handle_classification(context)

        # Without swarm, should default to GeneralResumeAgent
        self.assertEqual(result.detected_domain, 'GeneralResumeAgent')

    def test_handle_export(self):
        """Test export stage."""
        from agents.graph_pipeline import PipelineContext

        context = PipelineContext(
            pipeline_id="TEST-006",
            original_resume="Test resume for export.",
            formatted_output="Formatted test resume content.",
            export_formats=['txt', 'md', 'html'],
        )

        result = self.pipeline._handle_export(context)

        self.assertIn('txt', result.export_paths)

    def test_get_pipeline_stats(self):
        """Test pipeline statistics."""
        from agents.graph_pipeline import PipelineContext

        context = PipelineContext(
            pipeline_id="TEST-007",
            original_resume="Test resume.",
        )

        stats = self.pipeline.get_pipeline_stats(context)

        self.assertEqual(stats['pipeline_id'], "TEST-007")
        self.assertIn('stages_completed', stats)
        self.assertIn('detected_domain', stats)


class TestWorkflowTemplates(unittest.TestCase):
    """Test the Workflow Templates."""

    def test_list_templates(self):
        """Test listing all templates."""
        from agents.workflow_templates import WorkflowTemplates

        templates = WorkflowTemplates.list_templates()

        self.assertIsInstance(templates, list)
        self.assertGreaterEqual(len(templates), 5)

        template_ids = [t['id'] for t in templates]
        self.assertIn('basic', template_ids)
        self.assertIn('optimal', template_ids)
        self.assertIn('premium', template_ids)

    def test_get_template_config(self):
        """Test getting template configuration."""
        from agents.workflow_templates import WorkflowTemplates

        config = WorkflowTemplates.get_template_config('basic')

        self.assertIsNotNone(config)
        self.assertEqual(config.name, "Basic Professional")

    def test_get_invalid_template(self):
        """Test getting invalid template returns None."""
        from agents.workflow_templates import WorkflowTemplates

        config = WorkflowTemplates.get_template_config('nonexistent')

        self.assertIsNone(config)

    def test_recommend_template_ats_priority(self):
        """Test template recommendation with ATS priority."""
        from agents.workflow_templates import WorkflowTemplates

        result = WorkflowTemplates.recommend_template(
            industry="healthcare",
            ats_priority=True,
        )

        self.assertEqual(result, 'basic')

    def test_recommend_template_academic(self):
        """Test template recommendation for academic."""
        from agents.workflow_templates import WorkflowTemplates

        result = WorkflowTemplates.recommend_template(
            industry="academic",
            ats_priority=False,
        )

        self.assertEqual(result, 'academic')

    def test_recommend_template_creative(self):
        """Test template recommendation for creative."""
        from agents.workflow_templates import WorkflowTemplates

        result = WorkflowTemplates.recommend_template(
            industry="design",
            ats_priority=False,
        )

        self.assertEqual(result, 'creative')

    def test_compare_templates(self):
        """Test comparing multiple templates."""
        from agents.workflow_templates import WorkflowTemplates

        comparison = WorkflowTemplates.compare_templates(['basic', 'premium'])

        self.assertIn('basic', comparison)
        self.assertIn('premium', comparison)


if __name__ == '__main__':
    unittest.main()
