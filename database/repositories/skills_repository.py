"""
CV Architect Pro - Skills Repository
Data access layer for skills database.
"""

import logging
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func

from database.models import Skill

logger = logging.getLogger(__name__)


class SkillsRepository:
    """Repository for Skill model operations."""
    
    def __init__(self, session: Session):
        """Initialize with database session."""
        self.session = session
    
    def create(
        self,
        name: str,
        category: Optional[str] = None,
        domain: Optional[str] = None,
        is_technical: bool = True,
        popularity_score: float = 0.0,
    ) -> Skill:
        """Create a new skill entry."""
        skill = Skill(
            name=name.lower().strip(),
            category=category,
            domain=domain,
            is_technical=is_technical,
            popularity_score=popularity_score,
        )
        self.session.add(skill)
        self.session.flush()
        return skill
    
    def get_by_id(self, skill_id: str) -> Optional[Skill]:
        """Get skill by ID."""
        return self.session.query(Skill).filter(Skill.id == skill_id).first()
    
    def get_by_name(self, name: str) -> Optional[Skill]:
        """Get skill by name."""
        return (
            self.session.query(Skill)
            .filter(func.lower(Skill.name) == name.lower().strip())
            .first()
        )
    
    def get_or_create(
        self,
        name: str,
        category: Optional[str] = None,
        domain: Optional[str] = None,
        is_technical: bool = True,
    ) -> Skill:
        """Get existing skill or create a new one."""
        skill = self.get_by_name(name)
        if skill:
            return skill
        return self.create(
            name=name,
            category=category,
            domain=domain,
            is_technical=is_technical,
        )
    
    def search(self, query: str, limit: int = 20) -> List[Skill]:
        """Search skills by name."""
        return (
            self.session.query(Skill)
            .filter(Skill.name.ilike(f"%{query}%"))
            .order_by(Skill.popularity_score.desc())
            .limit(limit)
            .all()
        )
    
    def get_by_domain(self, domain: str, limit: int = 50) -> List[Skill]:
        """Get skills for a specific domain."""
        return (
            self.session.query(Skill)
            .filter(Skill.domain == domain)
            .order_by(Skill.popularity_score.desc())
            .limit(limit)
            .all()
        )
    
    def get_by_category(self, category: str, limit: int = 50) -> List[Skill]:
        """Get skills by category."""
        return (
            self.session.query(Skill)
            .filter(Skill.category == category)
            .order_by(Skill.popularity_score.desc())
            .limit(limit)
            .all()
        )
    
    def get_technical_skills(self, limit: int = 100) -> List[Skill]:
        """Get all technical skills."""
        return (
            self.session.query(Skill)
            .filter(Skill.is_technical == True)
            .order_by(Skill.popularity_score.desc())
            .limit(limit)
            .all()
        )
    
    def get_soft_skills(self, limit: int = 50) -> List[Skill]:
        """Get all soft skills."""
        return (
            self.session.query(Skill)
            .filter(Skill.is_technical == False)
            .order_by(Skill.popularity_score.desc())
            .limit(limit)
            .all()
        )
    
    def get_top_skills(self, domain: Optional[str] = None, limit: int = 20) -> List[Skill]:
        """Get top skills overall or by domain."""
        query = self.session.query(Skill)
        if domain:
            query = query.filter(Skill.domain == domain)
        return query.order_by(Skill.popularity_score.desc()).limit(limit).all()
    
    def increment_popularity(self, skill_id: str, amount: float = 1.0) -> bool:
        """Increment skill popularity score."""
        skill = self.get_by_id(skill_id)
        if skill:
            skill.popularity_score += amount
            self.session.flush()
            return True
        return False
    
    def bulk_create(self, skills_data: List[Dict[str, Any]]) -> List[Skill]:
        """Bulk create skills."""
        skills = []
        for data in skills_data:
            existing = self.get_by_name(data['name'])
            if not existing:
                skill = self.create(**data)
                skills.append(skill)
        self.session.flush()
        logger.info(f"Bulk created {len(skills)} new skills")
        return skills
    
    def get_all_categories(self) -> List[str]:
        """Get all unique skill categories."""
        from sqlalchemy import distinct
        result = (
            self.session.query(distinct(Skill.category))
            .filter(Skill.category.isnot(None))
            .all()
        )
        return sorted([r[0] for r in result if r[0]])
    
    def get_all_domains(self) -> List[str]:
        """Get all unique skill domains."""
        from sqlalchemy import distinct
        result = (
            self.session.query(distinct(Skill.domain))
            .filter(Skill.domain.isnot(None))
            .all()
        )
        return sorted([r[0] for r in result if r[0]])
    
    def count_by_domain(self) -> Dict[str, int]:
        """Count skills by domain."""
        from sqlalchemy import distinct
        result = (
            self.session.query(Skill.domain, func.count(Skill.id))
            .filter(Skill.domain.isnot(None))
            .group_by(Skill.domain)
            .all()
        )
        return {r[0]: r[1] for r in result}
    
    def delete(self, skill_id: str) -> bool:
        """Delete a skill."""
        skill = self.get_by_id(skill_id)
        if skill:
            self.session.delete(skill)
            self.session.flush()
            return True
        return False