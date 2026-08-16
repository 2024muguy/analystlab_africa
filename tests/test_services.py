"""
CV Architect Pro - Service Tests
Tests for business logic service layer.
"""

import os
import sys
import unittest
from unittest.mock import Mock, patch, MagicMock, PropertyMock

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Mock the LLM initialization to avoid requiring a Gemini API key
# This must be done before importing any services that use agents
_mock_llm_init = MagicMock()
patch('agents.base_agent.BaseAgent._initialize_llm', _mock_llm_init).start()


class TestResumeService(unittest.TestCase):
    """Test the Resume Service."""
    
    def setUp(self):
        """Set up test fixtures."""
        from services.resume_service import ResumeService
        self.service = ResumeService()
    
    def test_service_initialization(self):
        """Test service initializes correctly."""
        from services.resume_service import ResumeService
        
        service = ResumeService()
        
        self.assertIsNotNone(service)
        self.assertIsNotNone(service.swarm)
        self.assertIsNotNone(service.pipeline)
    
    def test_extract_keywords(self):
        """Test keyword extraction from job description."""
        job_desc = """
        Python Developer with AWS and Docker experience.
        5+ years required. Bachelor's degree.
        """
        
        result = self.service.extract_keywords(job_desc)
        
        self.assertIn('technical_skills', result)
        self.assertIn('soft_skills', result)
        self.assertIn('experience_requirements', result)
    
    def test_get_template_recommendation(self):
        """Test template recommendation."""
        result = self.service.get_template_recommendation(
            industry="healthcare",
            experience_level="mid",
        )
        
        self.assertIn(result, ['basic', 'optimal', 'premium', 'academic', 'creative'])
    
    def test_list_templates(self):
        """Test listing templates."""
        templates = self.service.list_templates()
        
        self.assertIsInstance(templates, list)
        self.assertGreater(len(templates), 0)
        
        # Each template should have required fields
        for template in templates:
            self.assertIn('id', template)
            self.assertIn('name', template)
            self.assertIn('description', template)


class TestCoverLetterService(unittest.TestCase):
    """Test the Cover Letter Service."""
    
    def setUp(self):
        """Set up test fixtures."""
        from services.cover_letter_service import CoverLetterService
        self.service = CoverLetterService()
    
    def test_service_initialization(self):
        """Test service initializes correctly."""
        from services.cover_letter_service import CoverLetterService
        
        service = CoverLetterService()
        
        self.assertIsNotNone(service)
        self.assertIsNotNone(service.swarm)
    
    def test_generate_cover_letter(self):
        """Test cover letter generation."""
        # Mock the swarm's generate_cover_letter method
        # It returns a SwarmResult object with attributes
        mock_result = MagicMock()
        mock_result.success = True
        mock_result.content = 'Dear Hiring Manager...'
        mock_result.final_agent = 'EngineeringResumeAgent'
        mock_result.confidence_score = 0.92
        mock_result.error = None
        
        self.service.swarm.generate_cover_letter = MagicMock(return_value=mock_result)
        
        result = self.service.generate(
            resume_text="Test resume content for cover letter generation.",
            job_description="Test job description.",
            tone="Professional",
        )
        
        self.assertTrue(result['success'])
        self.assertIsNotNone(result['content'])


class TestATSService(unittest.TestCase):
    """Test the ATS Service."""
    
    def setUp(self):
        """Set up test fixtures."""
        from services.ats_service import ATSService
        self.service = ATSService()
    
    def test_service_initialization(self):
        """Test service initializes correctly."""
        from services.ats_service import ATSService
        
        service = ATSService()
        
        self.assertIsNotNone(service)
        self.assertIsNotNone(service.scorer)
        self.assertIsNotNone(service.agent)
    
    def test_score_resume(self):
        """Test resume ATS scoring."""
        resume = """
        John Doe
        john@email.com | (555) 123-4567
        
        EXPERIENCE
        Senior Software Engineer at TechCorp
        • Developed Python applications
        • Used AWS for cloud deployment
        
        EDUCATION
        Bachelor of Science in Computer Science
        
        SKILLS
        Python, Java, AWS, Docker
        """
        
        job_desc = """
        Software Engineer with Python and AWS experience.
        Bachelor's degree required.
        """
        
        result = self.service.score_resume(resume, job_desc)
        
        self.assertIn('overall_score', result)
        self.assertIn('breakdown', result)
        self.assertIn('suggestions', result)
        self.assertIn('ats_friendly', result)
    
    def test_score_empty_inputs(self):
        """Test scoring with empty inputs."""
        result = self.service.score_resume("", "")
        
        self.assertEqual(result['overall_score'], 0)


class TestProfileService(unittest.TestCase):
    """Test the Profile Service."""
    
    def setUp(self):
        """Set up test fixtures."""
        from services.profile_service import ProfileService
        self.service = ProfileService()
    
    def test_service_initialization(self):
        """Test service initializes correctly."""
        from services.profile_service import ProfileService
        
        service = ProfileService()
        
        self.assertIsNotNone(service)
    
    def test_get_profile(self):
        """Test getting user profile."""
        profile = self.service.get_profile("USR-001")
        
        self.assertEqual(profile['user_id'], "USR-001")
        self.assertIn('preferences', profile)
        self.assertIn('stats', profile)
    
    def test_update_preferences(self):
        """Test updating user preferences."""
        result = self.service.update_preferences(
            "USR-001",
            {"default_template": "premium"}
        )
        
        self.assertTrue(result)
    
    def test_get_stats(self):
        """Test getting user stats."""
        stats = self.service.get_stats("USR-001")
        
        self.assertIn('total_generations', stats)
        self.assertIn('resume_count', stats)
        self.assertIn('cover_letter_count', stats)


class TestJobService(unittest.TestCase):
    """Test the Job Service."""
    
    def setUp(self):
        """Set up test fixtures."""
        from services.job_service import JobService
        self.service = JobService()
    
    def test_service_initialization(self):
        """Test service initializes correctly."""
        from services.job_service import JobService
        
        service = JobService()
        
        self.assertIsNotNone(service)
    
    def test_analyze_job(self):
        """Test job description analysis."""
        job_desc = """
        Senior Python Developer
        
        Requirements:
        - 5+ years Python experience
        - AWS and Docker
        - Bachelor's degree
        - Strong communication skills
        """
        
        result = self.service.analyze_job(job_desc)
        
        self.assertIn('technical_skills', result)
        self.assertIn('soft_skills', result)
        self.assertIn('experience_required', result)
    
    def test_save_job(self):
        """Test saving a job description."""
        result = self.service.save_job(
            user_id="USR-001",
            job_description="Test job description.",
            job_title="Software Engineer",
            company="TechCorp",
        )
        
        self.assertIn('job_id', result)
        self.assertEqual(result['user_id'], "USR-001")
    
    def test_list_jobs(self):
        """Test listing saved jobs."""
        jobs = self.service.list_jobs("USR-001")
        
        self.assertIsInstance(jobs, list)


class TestVersionService(unittest.TestCase):
    """Test the Version Service."""
    
    def setUp(self):
        """Set up test fixtures."""
        from services.version_service import VersionService
        self.service = VersionService()
    
    def test_service_initialization(self):
        """Test service initializes correctly."""
        from services.version_service import VersionService
        
        service = VersionService()
        
        self.assertIsNotNone(service)
    
    def test_save_version(self):
        """Test saving a resume version."""
        result = self.service.save_version(
            user_id="USR-001",
            resume_content="Updated resume content for version testing.",
            metadata={
                "version_number": 1,
                "domain": "Engineering",
                "template": "basic",
                "ats_score": 82.0,
            },
        )
        
        self.assertIn('version_id', result)
        self.assertEqual(result['user_id'], "USR-001")
        self.assertEqual(result['version_number'], 1)
    
    def test_get_versions(self):
        """Test getting version history."""
        versions = self.service.get_versions("USR-001")
        
        self.assertIsInstance(versions, list)
    
    def test_compare_versions(self):
        """Test comparing versions."""
        result = self.service.compare_versions("VER-001", "VER-002")
        
        self.assertIn('version_1', result)
        self.assertIn('version_2', result)
        self.assertIn('differences', result)
    
    def test_restore_version(self):
        """Test restoring a version."""
        result = self.service.restore_version("VER-001", "USR-001")
        
        self.assertTrue(result)


if __name__ == '__main__':
    unittest.main()