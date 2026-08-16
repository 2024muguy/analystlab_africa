"""
CV Architect Pro - Database Tests
Tests for database connection, models, and repositories.
"""

import os
import sys
import unittest
import tempfile
from datetime import datetime

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestDatabaseConnection(unittest.TestCase):
    """Test database connection and initialization."""
    
    def setUp(self):
        """Set up test database."""
        # Use a unique database name to avoid conflicts
        self.db_name = 'test_connection.db'
        os.environ['DATABASE_URL'] = f'sqlite:///{self.db_name}'
    
    def tearDown(self):
        """Clean up test database."""
        # Close any open connections first to avoid file locking issues
        from database.connection import close_connection
        close_connection()
        
        # Now try to remove the database file
        if os.path.exists(self.db_name):
            try:
                os.remove(self.db_name)
            except PermissionError:
                pass  # File might still be locked, will be cleaned up later
    
    def test_get_database_url(self):
        """Test database URL retrieval."""
        from database.connection import get_database_url
        
        url = get_database_url()
        
        self.assertIsNotNone(url)
        self.assertIn('sqlite', url)
    
    def test_get_engine(self):
        """Test SQLAlchemy engine creation."""
        from database.connection import get_engine
        
        engine = get_engine()
        
        self.assertIsNotNone(engine)
    
    def test_get_session(self):
        """Test session creation."""
        from database.connection import get_session
        
        session = get_session()
        
        self.assertIsNotNone(session)
        session.close()
    
    def test_init_database(self):
        """Test database initialization."""
        from database.connection import init_database, get_engine, close_connection
        
        # Close any existing connections first
        close_connection()
        
        # Import all models to ensure they're registered with Base metadata
        import database.models  # noqa: F401
        
        # Create tables
        init_database()
        
        # Verify tables exist
        engine = get_engine()
        from sqlalchemy import inspect
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        
        self.assertIn('users', tables)
        self.assertIn('resumes', tables)
        self.assertIn('cover_letters', tables)
        self.assertIn('ats_reports', tables)
        self.assertIn('job_descriptions', tables)
        self.assertIn('skills', tables)
        self.assertIn('resume_versions', tables)


class TestDatabaseModels(unittest.TestCase):
    """Test SQLAlchemy models."""
    
    @classmethod
    def setUpClass(cls):
        """Set up test database once for the entire test class."""
        cls.db_name = 'test_models.db'
        os.environ['DATABASE_URL'] = f'sqlite:///{cls.db_name}'
        
        # Import all models to register them with Base metadata
        import database.models  # noqa: F401
        
        from database.connection import init_database, get_session, close_connection
        # Close any existing connections
        close_connection()
        init_database()
        cls.session = get_session()
    
    @classmethod
    def tearDownClass(cls):
        """Clean up after all tests in this class."""
        cls.session.close()
        from database.connection import close_connection
        close_connection()
        
        if os.path.exists(cls.db_name):
            try:
                os.remove(cls.db_name)
            except PermissionError:
                pass
    
    def setUp(self):
        """Begin a nested transaction before each test for rollback."""
        self.session.begin_nested()
    
    def tearDown(self):
        """Rollback the transaction after each test."""
        self.session.rollback()
    
    def test_create_user(self):
        """Test creating a user."""
        from database.models import User
        
        user = User(
            email="test@example.com",
            name="Test User",
            preferences={"default_template": "basic"},
        )
        self.session.add(user)
        self.session.flush()
        
        self.assertIsNotNone(user.id)
        self.assertEqual(user.email, "test@example.com")
        self.assertEqual(user.name, "Test User")
        self.assertEqual(user.preferences["default_template"], "basic")
    
    def test_create_resume(self):
        """Test creating a resume."""
        from database.models import User, Resume
        
        # Create user first
        user = User(email="resume_test@example.com")
        self.session.add(user)
        self.session.flush()
        
        # Create resume
        resume = Resume(
            user_id=user.id,
            title="My Resume",
            content="Professional resume content...",
            domain="Engineering",
            template="optimal",
            ats_score=85.5,
        )
        self.session.add(resume)
        self.session.flush()
        
        self.assertIsNotNone(resume.id)
        self.assertEqual(resume.user_id, user.id)
        self.assertEqual(resume.domain, "Engineering")
        self.assertEqual(resume.ats_score, 85.5)
        # Note: word_count is nullable and not auto-calculated by the model
        # It would need to be set explicitly or handled by application logic
    
    def test_create_cover_letter(self):
        """Test creating a cover letter."""
        from database.models import User, CoverLetter
        
        user = User(email="cover_test@example.com")
        self.session.add(user)
        self.session.flush()
        
        cover = CoverLetter(
            user_id=user.id,
            content="Dear Hiring Manager...",
            tone="Professional",
            domain="Engineering",
            confidence_score=0.92,
        )
        self.session.add(cover)
        self.session.flush()
        
        self.assertIsNotNone(cover.id)
        self.assertEqual(cover.tone, "Professional")
        self.assertEqual(cover.confidence_score, 0.92)
    
    def test_create_ats_report(self):
        """Test creating an ATS report."""
        from database.models import User, ATSReport
        
        user = User(email="ats_test@example.com")
        self.session.add(user)
        self.session.flush()
        
        report = ATSReport(
            user_id=user.id,
            overall_score=78.5,
            breakdown={"keyword_match": {"score": 80}},
            matched_keywords=["python", "aws"],
            missing_keywords=["docker"],
            suggestions=["Add Docker experience"],
            estimated_ranking="Top 25%",
        )
        self.session.add(report)
        self.session.flush()
        
        self.assertIsNotNone(report.id)
        self.assertEqual(report.overall_score, 78.5)
        self.assertEqual(len(report.matched_keywords), 2)
    
    def test_create_job_description(self):
        """Test creating a job description."""
        from database.models import User, JobDescription
        
        user = User(email="job_test@example.com")
        self.session.add(user)
        self.session.flush()
        
        job = JobDescription(
            user_id=user.id,
            title="Senior Software Engineer",
            company="TechCorp Inc.",
            content="We are seeking a Senior Software Engineer...",
            extracted_keywords={"technical_skills": ["python", "aws"]},
        )
        self.session.add(job)
        self.session.flush()
        
        self.assertIsNotNone(job.id)
        self.assertEqual(job.title, "Senior Software Engineer")
        self.assertEqual(job.company, "TechCorp Inc.")
    
    def test_create_skill(self):
        """Test creating a skill."""
        from database.models import Skill
        
        skill = Skill(
            name="Python",  # Model stores name as-is, repository converts to lowercase
            category="Programming Language",
            domain="Engineering",
            is_technical=True,
            popularity_score=95.0,
        )
        self.session.add(skill)
        self.session.flush()
        
        self.assertIsNotNone(skill.id)
        self.assertEqual(skill.name, "Python")  # Model stores the original case
        self.assertTrue(skill.is_technical)
    
    def test_create_resume_version(self):
        """Test creating a resume version."""
        from database.models import User, Resume, ResumeVersion
        
        user = User(email="version_test@example.com")
        self.session.add(user)
        self.session.flush()
        
        resume = Resume(user_id=user.id, content="Original content")
        self.session.add(resume)
        self.session.flush()
        
        version = ResumeVersion(
            resume_id=resume.id,
            version_number=1,
            content="Original content",
            domain="Engineering",
        )
        self.session.add(version)
        self.session.flush()
        
        self.assertIsNotNone(version.id)
        self.assertEqual(version.version_number, 1)


class TestRepositories(unittest.TestCase):
    """Test repository pattern implementations."""
    
    @classmethod
    def setUpClass(cls):
        """Set up test database and repositories once for the entire class."""
        cls.db_name = 'test_repos.db'
        os.environ['DATABASE_URL'] = f'sqlite:///{cls.db_name}'
        
        # Import all models to register with Base metadata
        import database.models  # noqa: F401
        
        from database.connection import init_database, get_session, close_connection
        # Close any existing connections
        close_connection()
        init_database()
        cls.session = get_session()
        
        from database.repositories.user_repository import UserRepository
        from database.repositories.resume_repository import ResumeRepository
        from database.repositories.cover_letter_repository import CoverLetterRepository
        from database.repositories.ats_repository import ATSRepository
        from database.repositories.job_repository import JobRepository
        from database.repositories.skills_repository import SkillsRepository
        from database.repositories.version_repository import VersionRepository
        
        cls.user_repo = UserRepository(cls.session)
        cls.resume_repo = ResumeRepository(cls.session)
        cls.cover_repo = CoverLetterRepository(cls.session)
        cls.ats_repo = ATSRepository(cls.session)
        cls.job_repo = JobRepository(cls.session)
        cls.skills_repo = SkillsRepository(cls.session)
        cls.version_repo = VersionRepository(cls.session)
    
    @classmethod
    def tearDownClass(cls):
        """Clean up after all tests in this class."""
        cls.session.close()
        from database.connection import close_connection
        close_connection()
        
        if os.path.exists(cls.db_name):
            try:
                os.remove(cls.db_name)
            except PermissionError:
                pass
    
    def setUp(self):
        """Begin a nested transaction before each test for isolation."""
        self.session.begin_nested()
    
    def tearDown(self):
        """Rollback after each test to keep database clean."""
        self.session.rollback()
    
    def test_user_repository_create_and_get(self):
        """Test user creation and retrieval."""
        user = self.user_repo.create(email="repo_test@example.com", name="Repo Test")
        self.session.flush()
        
        retrieved = self.user_repo.get_by_id(user.id)
        
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.email, "repo_test@example.com")
    
    def test_user_repository_get_by_email(self):
        """Test user retrieval by email."""
        self.user_repo.create(email="find_me@example.com")
        self.session.flush()
        
        user = self.user_repo.get_by_email("find_me@example.com")
        
        self.assertIsNotNone(user)
    
    def test_user_repository_get_or_create(self):
        """Test get or create pattern."""
        # Create new
        user1 = self.user_repo.get_or_create(email="new@example.com")
        self.session.flush()
        self.assertIsNotNone(user1)
        
        # Get existing
        user2 = self.user_repo.get_or_create(email="new@example.com")
        self.assertEqual(user1.id, user2.id)
    
    def test_user_repository_update_preferences(self):
        """Test updating user preferences."""
        user = self.user_repo.create(email="prefs@example.com")
        self.session.flush()
        
        result = self.user_repo.update_preferences(
            user.id,
            {"default_template": "premium", "auto_approve": True}
        )
        
        self.assertTrue(result)
        
        updated = self.user_repo.get_by_id(user.id)
        self.assertEqual(updated.preferences["default_template"], "premium")
    
    def test_resume_repository_create_and_get(self):
        """Test resume creation and retrieval."""
        user = self.user_repo.create(email="resume_repo@example.com")
        self.session.flush()
        
        resume = self.resume_repo.create(
            user_id=user.id,
            content="Test resume content for repository testing.",
            title="Test Resume",
            domain="Engineering",
            template="basic",
        )
        self.session.flush()
        
        retrieved = self.resume_repo.get_by_id(resume.id)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.title, "Test Resume")
    
    def test_resume_repository_get_by_user(self):
        """Test getting resumes by user."""
        user = self.user_repo.create(email="multi_resume@example.com")
        self.session.flush()
        
        self.resume_repo.create(user_id=user.id, content="Resume 1")
        self.resume_repo.create(user_id=user.id, content="Resume 2")
        self.resume_repo.create(user_id=user.id, content="Resume 3")
        self.session.flush()
        
        resumes = self.resume_repo.get_by_user(user.id)
        
        self.assertEqual(len(resumes), 3)
    
    def test_skills_repository_create_and_search(self):
        """Test skill creation and search."""
        # Repository stores names in lowercase, search is case-insensitive
        self.skills_repo.create(name="Python", category="Programming", domain="Engineering")
        self.skills_repo.create(name="JavaScript", category="Programming", domain="Engineering")
        self.skills_repo.create(name="Leadership", category="Soft Skill", is_technical=False)
        self.session.flush()
        
        # Search for "Python" - should find the lowercase "python" entry
        results = self.skills_repo.search("Python")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].name, "python")  # Repository stores lowercase
        
        tech_skills = self.skills_repo.get_technical_skills()
        self.assertEqual(len(tech_skills), 2)
        
        soft_skills = self.skills_repo.get_soft_skills()
        self.assertEqual(len(soft_skills), 1)
    
    def test_version_repository_create_and_trend(self):
        """Test version creation and trend."""
        user = self.user_repo.create(email="version_repo@example.com")
        self.session.flush()
        
        resume = self.resume_repo.create(user_id=user.id, content="Resume v1")
        self.session.flush()
        
        v1 = self.version_repo.create(
            resume_id=resume.id,
            content="Resume v1",
            version_number=1,
            ats_score=70.0,
        )
        
        v2 = self.version_repo.create(
            resume_id=resume.id,
            content="Resume v2 - improved",
            version_number=2,
            ats_score=85.0,
        )
        self.session.flush()
        
        versions = self.version_repo.get_by_resume(resume.id)
        self.assertEqual(len(versions), 2)
        
        latest = self.version_repo.get_latest(resume.id)
        self.assertEqual(latest.version_number, 2)
        
        next_num = self.version_repo.get_next_version_number(resume.id)
        self.assertEqual(next_num, 3)


if __name__ == '__main__':
    unittest.main()