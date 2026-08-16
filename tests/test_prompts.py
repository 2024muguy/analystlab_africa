"""
CV Architect Pro - Prompt Tests
Tests for prompt engineering, system prompts, and prompt configuration.
"""

import os
import sys
import json
import unittest

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestSystemPrompts(unittest.TestCase):
    """Test system prompt configurations."""
    
    def setUp(self):
        """Load system prompts."""
        prompts_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            'prompts',
            'system_prompts.json'
        )
        
        if os.path.exists(prompts_path):
            with open(prompts_path, 'r', encoding='utf-8') as f:
                self.prompts = json.load(f)
        else:
            self.prompts = {}
    
    def test_prompts_file_exists(self):
        """Test system prompts file exists."""
        prompts_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            'prompts',
            'system_prompts.json'
        )
        
        self.assertTrue(
            os.path.exists(prompts_path),
            "system_prompts.json should exist"
        )
    
    def test_orchestrator_prompt_exists(self):
        """Test orchestrator prompt is defined."""
        self.assertIn('orchestrator', self.prompts)
        self.assertIn('system_prompt', self.prompts['orchestrator'])
        self.assertTrue(len(self.prompts['orchestrator']['system_prompt']) > 0)
    
    def test_all_domain_agents_have_prompts(self):
        """Test all domain agents have system prompts."""
        expected_agents = [
            'medical_agent',
            'legal_agent',
            'engineering_agent',
            'business_agent',
            'pr_agent',
            'academic_agent',
            'general_agent',
        ]
        
        for agent in expected_agents:
            self.assertIn(agent, self.prompts, f"{agent} should exist in prompts")
            self.assertIn('system_prompt', self.prompts[agent])
            self.assertIn('domain', self.prompts[agent])
    
    def test_ats_scorer_prompt_exists(self):
        """Test ATS scorer prompt is defined."""
        self.assertIn('ats_scorer', self.prompts)
        self.assertIn('system_prompt', self.prompts['ats_scorer'])
    
    def test_prompts_have_valid_temperature(self):
        """Test all prompts have valid temperature values."""
        for key, prompt in self.prompts.items():
            if 'temperature' in prompt:
                temp = prompt['temperature']
                self.assertGreaterEqual(temp, 0.0)
                self.assertLessEqual(temp, 1.0)
    
    def test_prompts_have_valid_max_tokens(self):
        """Test all prompts have valid max_tokens."""
        for key, prompt in self.prompts.items():
            if 'max_tokens' in prompt:
                tokens = prompt['max_tokens']
                self.assertGreater(tokens, 0)
                self.assertLessEqual(tokens, 8000)
    
    def test_medical_prompt_contains_keywords(self):
        """Test medical prompt contains relevant domain terms."""
        if 'medical_agent' in self.prompts:
            prompt = self.prompts['medical_agent']['system_prompt'].lower()
            self.assertTrue(
                any(term in prompt for term in ['clinical', 'patient', 'medical', 'healthcare']),
                "Medical prompt should contain healthcare terms"
            )
    
    def test_legal_prompt_contains_keywords(self):
        """Test legal prompt contains relevant domain terms."""
        if 'legal_agent' in self.prompts:
            prompt = self.prompts['legal_agent']['system_prompt'].lower()
            self.assertTrue(
                any(term in prompt for term in ['legal', 'litigation', 'attorney', 'law']),
                "Legal prompt should contain legal terms"
            )
    
    def test_engineering_prompt_contains_keywords(self):
        """Test engineering prompt contains relevant domain terms."""
        if 'engineering_agent' in self.prompts:
            prompt = self.prompts['engineering_agent']['system_prompt'].lower()
            self.assertTrue(
                any(term in prompt for term in ['software', 'engineer', 'developer', 'technical']),
                "Engineering prompt should contain technical terms"
            )


class TestFewShotExamples(unittest.TestCase):
    """Test few-shot example configurations."""
    
    def setUp(self):
        """Load few-shot examples."""
        examples_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            'prompts',
            'few_shot_examples.json'
        )
        
        if os.path.exists(examples_path):
            with open(examples_path, 'r', encoding='utf-8') as f:
                self.examples = json.load(f)
        else:
            self.examples = {}
    
    def test_examples_file_exists(self):
        """Test few-shot examples file exists."""
        examples_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            'prompts',
            'few_shot_examples.json'
        )
        
        self.assertTrue(
            os.path.exists(examples_path),
            "few_shot_examples.json should exist"
        )
    
    def test_medical_examples_exist(self):
        """Test medical examples are defined."""
        self.assertIn('medical_examples', self.examples)
        self.assertGreater(len(self.examples['medical_examples']), 0)
    
    def test_legal_examples_exist(self):
        """Test legal examples are defined."""
        self.assertIn('legal_examples', self.examples)
        self.assertGreater(len(self.examples['legal_examples']), 0)
    
    def test_engineering_examples_exist(self):
        """Test engineering examples are defined."""
        self.assertIn('engineering_examples', self.examples)
        self.assertGreater(len(self.examples['engineering_examples']), 0)
    
    def test_business_examples_exist(self):
        """Test business examples are defined."""
        self.assertIn('business_examples', self.examples)
        self.assertGreater(len(self.examples['business_examples']), 0)
    
    def test_examples_have_input_output(self):
        """Test all examples have input and output fields."""
        for category, examples in self.examples.items():
            for example in examples:
                self.assertIn('input', example, f"Example in {category} missing 'input'")
                self.assertIn('output', example, f"Example in {category} missing 'output'")
                self.assertTrue(len(example['input']) > 0)
                self.assertTrue(len(example['output']) > 0)


class TestPromptConfig(unittest.TestCase):
    """Test prompt configuration YAML."""
    
    def setUp(self):
        """Load prompt config."""
        import yaml
        
        config_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            'prompts',
            'prompt_config.yaml'
        )
        
        if os.path.exists(config_path):
            # Open with UTF-8 encoding to handle special characters
            with open(config_path, 'r', encoding='utf-8') as f:
                self.config = yaml.safe_load(f)
        else:
            self.config = {}
    
    def test_config_file_exists(self):
        """Test prompt config file exists."""
        config_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            'prompts',
            'prompt_config.yaml'
        )
        
        self.assertTrue(
            os.path.exists(config_path),
            "prompt_config.yaml should exist"
        )
    
    def test_global_settings_exist(self):
        """Test global settings are defined."""
        self.assertIn('global', self.config)
        self.assertIn('temperature', self.config['global'])
        self.assertIn('max_tokens', self.config['global'])
    
    def test_domain_agent_configs_exist(self):
        """Test all domain agents have configs."""
        expected = ['medical', 'legal', 'engineering', 'business', 'pr', 'academic', 'general']
        
        self.assertIn('domain_agents', self.config)
        
        for agent in expected:
            self.assertIn(
                agent, self.config['domain_agents'],
                f"{agent} should have domain config"
            )
    
    def test_orchestrator_config_exists(self):
        """Test orchestrator config exists."""
        self.assertIn('orchestrator', self.config)
        self.assertIn('temperature', self.config['orchestrator'])
    
    def test_ats_scorer_config_exists(self):
        """Test ATS scorer config exists."""
        self.assertIn('ats_scorer', self.config)
    
    def test_quality_thresholds_exist(self):
        """Test quality thresholds are defined."""
        self.assertIn('quality', self.config)
        self.assertIn('min_confidence', self.config['quality'])
        self.assertIn('max_retries', self.config['quality'])
    
    def test_output_formatting_exists(self):
        """Test output formatting config exists."""
        self.assertIn('output', self.config)


class TestPromptConstruction(unittest.TestCase):
    """Test prompt construction from BaseAgent."""
    
    @staticmethod
    def _mock_llm_init(self):
        """Mock LLM initialization."""
        pass
    
    @staticmethod
    def _mock_process_resume(self, resume_text, job_description=None):
        """Mock process_resume abstract method."""
        from agents.base_agent import AgentResponse
        return AgentResponse(
            content="Mock response",
            agent_name=self.name,
            confidence_score=0.9,
            tokens_used=100,
            processing_time=0.5,
        )
    
    def setUp(self):
        """Set up a concrete test agent."""
        import agents.base_agent
        agents.base_agent.BaseAgent._initialize_llm = self._mock_llm_init
        
        from agents.base_agent import AgentConfig, BaseAgent
        
        # Create a concrete subclass that implements the abstract method
        class TestAgent(BaseAgent):
            def process_resume(self, resume_text, job_description=None):
                return self._mock_process_resume(resume_text, job_description)
        
        self.config = AgentConfig(
            name="TestAgent",
            domain="TestDomain",
            description="Test agent",
            system_prompt="You are a test agent. Be helpful.",
            temperature=0.7,
            max_tokens=1000,
            domain_keywords=["test", "example", "sample"],
            domain_certifications=["TEST-CERT"],
            domain_action_verbs=["Tested", "Validated"],
        )
        
        self.agent = TestAgent(self.config)
    
    def test_prompt_contains_system_instruction(self):
        """Test prompt includes system instruction."""
        prompt = self.agent.construct_prompt("Test input")
        
        self.assertIn("SYSTEM INSTRUCTION", prompt)
        self.assertIn("You are a test agent", prompt)
    
    def test_prompt_contains_user_input(self):
        """Test prompt includes user input."""
        prompt = self.agent.construct_prompt("This is my resume content.")
        
        self.assertIn("This is my resume content.", prompt)
    
    def test_prompt_contains_domain_context(self):
        """Test prompt includes domain context."""
        prompt = self.agent.construct_prompt("Test input")
        
        self.assertIn("DOMAIN CONTEXT", prompt)
        self.assertIn("TestDomain", prompt)
    
    def test_prompt_contains_keywords(self):
        """Test prompt includes domain keywords."""
        prompt = self.agent.construct_prompt("Test input")
        
        self.assertIn("test", prompt.lower())
        self.assertIn("example", prompt.lower())
    
    def test_prompt_with_additional_context(self):
        """Test prompt includes additional context."""
        prompt = self.agent.construct_prompt(
            "Test input",
            additional_context={
                "target_role": "Software Engineer",
                "company": "TechCorp",
            }
        )
        
        self.assertIn("Software Engineer", prompt)
        self.assertIn("TechCorp", prompt)


if __name__ == '__main__':
    unittest.main()