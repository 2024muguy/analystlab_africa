"""
CV Architect Pro - Schema Tests
Tests for Pydantic validation schemas.
"""

import os
import sys
import unittest
from datetime import datetime, timezone

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestResumeSchemas(unittest.TestCase):
    """Test resume Pydantic schemas."""
    
    def test_resume_create_schema_valid(self):
        """Test valid resume creation schema."""
        from schemas.resume_schema import ResumeCreateSchema
        
        data = {
            "content": "Professional resume with sufficient content for validation testing purposes.",
            "title": "My Resume",
            "template": "basic",
            "domain": "Engineering",
        }
        
        schema = ResumeCreateSchema(**data)
        
        self.assertEqual(schema.content, data["content"])
        self.assertEqual(schema.title, "My Resume")
        self.assertEqual(schema.template, "basic")
    
    def test_resume_create_schema_min_length(self):
        """Test resume content minimum length validation."""
        from schemas.resume_schema import ResumeCreateSchema
        from pydantic import ValidationError
        
        with self.assertRaises(ValidationError):
            ResumeCreateSchema(content="Too short")
    
    def test_resume_create_schema_defaults(self):
        """Test resume schema default values."""
        from schemas.resume_schema import ResumeCreateSchema
        
        data = {
            "content": "This is a valid resume content that meets the minimum length requirement for testing.",
        }
        
        schema = ResumeCreateSchema(**data)
        
        self.assertEqual(schema.template, "basic")
        self.assertIsNone(schema.title)
        self.assertIsNone(schema.domain)
    
    def test_resume_update_schema(self):
        """Test resume update schema."""
        from schemas.resume_schema import ResumeUpdateSchema
        
        data = {
            "title": "Updated Resume Title",
            "is_current": True,
        }
        
        schema = ResumeUpdateSchema(**data)
        
        self.assertEqual(schema.title, "Updated Resume Title")
        self.assertTrue(schema.is_current)
        self.assertIsNone(schema.content)
    
    def test_resume_schema_response(self):
        """Test resume response schema."""
        from schemas.resume_schema import ResumeSchema
        
        now = datetime.now(timezone.utc)
        data = {
            "id": "RES-001",
            "user_id": "USR-001",
            "title": "Test Resume",
            "content": "Resume content here",
            "original_content": None,  # Required field, nullable
            "domain": "Engineering",
            "template": "basic",
            "ats_score": 85.5,
            "word_count": 100,
            "is_current": True,
            "metadata_json": {},
            "created_at": now,
            "updated_at": now,
        }
        
        schema = ResumeSchema(**data)
        
        self.assertEqual(schema.id, "RES-001")
        self.assertEqual(schema.ats_score, 85.5)


class TestUserSchemas(unittest.TestCase):
    """Test user Pydantic schemas."""
    
    def test_user_create_schema(self):
        """Test user creation schema."""
        from schemas.user_schema import UserCreateSchema
        
        data = {
            "email": "test@example.com",
            "name": "Test User",
        }
        
        schema = UserCreateSchema(**data)
        
        self.assertEqual(schema.email, "test@example.com")
        self.assertEqual(schema.name, "Test User")
    
    def test_user_create_schema_defaults(self):
        """Test user schema default preferences."""
        from schemas.user_schema import UserCreateSchema
        
        schema = UserCreateSchema()
        
        self.assertIsNone(schema.email)
        self.assertIsNone(schema.name)
        self.assertIn("default_template", schema.preferences)
        self.assertEqual(schema.preferences["default_template"], "basic")
    
    def test_user_update_schema(self):
        """Test user update schema."""
        from schemas.user_schema import UserUpdateSchema
        
        data = {
            "name": "Updated Name",
            "preferences": {"default_template": "premium"},
        }
        
        schema = UserUpdateSchema(**data)
        
        self.assertEqual(schema.name, "Updated Name")
        self.assertEqual(schema.preferences["default_template"], "premium")
    
    def test_user_preferences_schema(self):
        """Test user preferences schema."""
        from schemas.user_schema import UserPreferencesSchema
        
        prefs = UserPreferencesSchema(
            default_template="optimal",
            default_language="fr",
            auto_approve=True,
        )
        
        self.assertEqual(prefs.default_template, "optimal")
        self.assertEqual(prefs.default_language, "fr")
        self.assertTrue(prefs.auto_approve)
    
    def test_user_stats_schema(self):
        """Test user stats schema."""
        from schemas.user_schema import UserStatsSchema
        
        stats = UserStatsSchema(
            total_generations=10,
            resume_count=5,
            cover_letter_count=3,
            average_ats_score=82.5,
        )
        
        self.assertEqual(stats.total_generations, 10)
        self.assertEqual(stats.resume_count, 5)
        self.assertEqual(stats.average_ats_score, 82.5)


class TestATSSchemas(unittest.TestCase):
    """Test ATS Pydantic schemas."""
    
    def test_ats_create_schema(self):
        """Test ATS creation schema."""
        from schemas.ats_schema import ATSCreateSchema
        
        data = {
            "resume_text": "Professional resume with Python and AWS experience for testing.",
            "job_description": "Looking for a Python developer with cloud experience.",
        }
        
        schema = ATSCreateSchema(**data)
        
        self.assertEqual(schema.resume_text, data["resume_text"])
        self.assertEqual(schema.job_description, data["job_description"])
    
    def test_ats_score_schema(self):
        """Test ATS score response schema."""
        from schemas.ats_schema import ATSScoreSchema
        
        data = {
            "overall_score": 78.5,
            "breakdown": {
                "keyword_match": {"score": 80, "weight": 0.4},
                "format": {"score": 75, "weight": 0.3},
                "content_similarity": {"score": 82, "weight": 0.3},
            },
            "matched_keywords": ["python", "aws"],
            "missing_keywords": ["docker"],
            "suggestions": ["Add Docker experience"],
            "ats_friendly": True,
            "estimated_ranking": "Top 25%",
        }
        
        schema = ATSScoreSchema(**data)
        
        self.assertEqual(schema.overall_score, 78.5)
        self.assertTrue(schema.ats_friendly)
        self.assertEqual(len(schema.matched_keywords), 2)


class TestJobSchemas(unittest.TestCase):
    """Test job description Pydantic schemas."""
    
    def test_job_create_schema(self):
        """Test job creation schema."""
        from schemas.job_schema import JobCreateSchema
        
        data = {
            "content": "We are seeking a Senior Developer with 5+ years experience...",
            "title": "Senior Software Engineer",
            "company": "TechCorp Inc.",
        }
        
        schema = JobCreateSchema(**data)
        
        self.assertEqual(schema.title, "Senior Software Engineer")
        self.assertEqual(schema.company, "TechCorp Inc.")
        self.assertTrue(schema.extract_keywords)
    
    def test_job_create_schema_defaults(self):
        """Test job schema defaults."""
        from schemas.job_schema import JobCreateSchema
        
        data = {
            "content": "Job description content for testing validation schema.",
        }
        
        schema = JobCreateSchema(**data)
        
        self.assertIsNone(schema.title)
        self.assertIsNone(schema.company)
        self.assertTrue(schema.extract_keywords)
    
    def test_job_update_schema(self):
        """Test job update schema."""
        from schemas.job_schema import JobUpdateSchema
        
        schema = JobUpdateSchema(title="Updated Title")
        
        self.assertEqual(schema.title, "Updated Title")
        self.assertIsNone(schema.content)


class TestVersionSchemas(unittest.TestCase):
    """Test version history Pydantic schemas."""
    
    def test_version_create_schema(self):
        """Test version creation schema."""
        from schemas.version_schema import VersionCreateSchema
        
        data = {
            "resume_id": "RES-001",
            "content": "Updated resume content for version 2 of testing with enough characters to pass validation.",
            "domain": "Engineering",
            "template": "optimal",
            "ats_score": 88.0,
            "change_description": "Added more quantifiable achievements",
        }
        
        schema = VersionCreateSchema(**data)
        
        self.assertEqual(schema.resume_id, "RES-001")
        self.assertEqual(schema.ats_score, 88.0)
    
    def test_version_compare_schema(self):
        """Test version comparison schema."""
        from schemas.version_schema import VersionCompareSchema
        
        data = {
            "version_id_1": "VER-001",
            "version_id_2": "VER-002",
        }
        
        schema = VersionCompareSchema(**data)
        
        self.assertEqual(schema.version_id_1, "VER-001")
        self.assertEqual(schema.version_id_2, "VER-002")
    
    def test_version_schema_response(self):
        """Test version response schema."""
        from schemas.version_schema import VersionSchema
        
        data = {
            "id": "VER-001",
            "resume_id": "RES-001",
            "version_number": 1,
            "content": "Version content here for testing.",
            "domain": "Engineering",
            "template": "basic",
            "ats_score": 75.0,
            "word_count": 50,
            "created_at": datetime.now(timezone.utc),
        }
        
        schema = VersionSchema(**data)
        
        self.assertEqual(schema.id, "VER-001")
        self.assertEqual(schema.version_number, 1)


class TestCoverLetterSchemas(unittest.TestCase):
    """Test cover letter Pydantic schemas."""
    
    def test_cover_letter_create_schema(self):
        """Test cover letter creation schema."""
        from schemas.cover_letter_schema import CoverLetterCreateSchema
        
        data = {
            "resume_text": "Professional resume with experience for testing cover letter generation.",
            "job_description": "We are looking for an experienced professional to join our team.",
            "tone": "Professional",
        }
        
        schema = CoverLetterCreateSchema(**data)
        
        self.assertEqual(schema.tone, "Professional")
    
    def test_cover_letter_create_defaults(self):
        """Test cover letter schema defaults."""
        from schemas.cover_letter_schema import CoverLetterCreateSchema
        
        data = {
            "resume_text": "Resume content for testing cover letter defaults in schema.",
            "job_description": "Job description for testing cover letter schema validation.",
        }
        
        schema = CoverLetterCreateSchema(**data)
        
        self.assertEqual(schema.tone, "Professional")
        self.assertIsNone(schema.force_domain)
    
    def test_cover_letter_schema_response(self):
        """Test cover letter response schema."""
        from schemas.cover_letter_schema import CoverLetterSchema
        
        data = {
            "id": "CL-001",
            "user_id": "USR-001",
            "content": "Dear Hiring Manager...",
            "tone": "Professional",
            "domain": "Engineering",
            "confidence_score": 0.92,
            "created_at": datetime.now(timezone.utc),
        }
        
        schema = CoverLetterSchema(**data)
        
        self.assertEqual(schema.id, "CL-001")
        self.assertEqual(schema.confidence_score, 0.92)


if __name__ == '__main__':
    unittest.main()