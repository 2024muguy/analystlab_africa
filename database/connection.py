"""
CV Architect Pro - Database Connection
Neon DB connection management using SQLAlchemy.
"""

import os
import logging
from typing import Optional
from sqlalchemy import create_engine, Engine
from sqlalchemy.orm import sessionmaker, Session

logger = logging.getLogger(__name__)

# Global engine and session factory
_engine: Optional[Engine] = None
_SessionFactory: Optional[sessionmaker] = None


def get_database_url() -> str:
    """
    Get the database URL from environment variables.
    
    Priority:
    1. NEON_DATABASE_URL environment variable
    2. DATABASE_URL environment variable
    3. SQLite fallback for local development
    """
    neon_url = os.getenv("NEON_DATABASE_URL")
    if neon_url:
        return neon_url
    
    db_url = os.getenv("DATABASE_URL")
    if db_url:
        return db_url
    
    # Local SQLite fallback
    logger.warning("No database URL found. Using SQLite fallback.")
    return "sqlite:///cv_architect.db"


def get_engine() -> Engine:
    """Get or create the SQLAlchemy engine."""
    global _engine
    
    if _engine is None:
        database_url = get_database_url()
        
        # Configure engine based on database type
        if "neon" in database_url.lower() or "postgresql" in database_url.lower():
            _engine = create_engine(
                database_url,
                pool_size=5,
                max_overflow=10,
                pool_pre_ping=True,
                echo=os.getenv("DB_ECHO", "false").lower() == "true",
            )
        else:
            # SQLite configuration
            _engine = create_engine(
                database_url,
                connect_args={"check_same_thread": False} if "sqlite" in database_url else {},
                echo=os.getenv("DB_ECHO", "false").lower() == "true",
            )
        
        logger.info(f"Database engine created: {database_url.split('@')[-1] if '@' in database_url else database_url}")
    
    return _engine


def get_session_factory() -> sessionmaker:
    """Get or create the session factory."""
    global _SessionFactory
    
    if _SessionFactory is None:
        engine = get_engine()
        _SessionFactory = sessionmaker(
            bind=engine,
            autocommit=False,
            autoflush=False,
        )
    
    return _SessionFactory


def get_session() -> Session:
    """Get a new database session."""
    factory = get_session_factory()
    return factory()


def init_database():
    """Initialize the database by creating all tables."""
    from .base import Base
    
    engine = get_engine()
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully.")


def close_connection():
    """Close the database connection."""
    global _engine, _SessionFactory
    
    if _engine:
        _engine.dispose()
        _engine = None
        _SessionFactory = None
        logger.info("Database connection closed.")