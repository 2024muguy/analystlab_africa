"""
CV Architect Pro - Template Database Server
Persistent MCP server for storing and managing CV templates with versioning.

Handles:
- Template CRUD operations
- Template versioning
- Template categorization
- Usage analytics
- Custom template storage
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class TemplateRecord:
    """Record for a stored CV template."""
    template_id: str
    name: str
    category: str
    version: str
    content: Dict[str, Any]
    created_at: str
    updated_at: str
    use_count: int = 0
    is_custom: bool = False
    tags: List[str] = field(default_factory=list)


class TemplateDatabaseServer:
    """
    Persistent MCP server for template storage and management.
    
    Provides versioned storage for CV templates with
    usage tracking and categorization.
    """
    
    def __init__(self, storage_path: Optional[str] = None):
        """Initialize the Template Database Server."""
        self.storage_path = storage_path or os.path.join(
            os.path.dirname(__file__), '..', '..', 'templates', 'template_db.json'
        )
        self.templates: Dict[str, TemplateRecord] = {}
        self._load_database()
    
    def _load_database(self):
        """Load template database from storage."""
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r') as f:
                    data = json.load(f)
                
                for template_data in data.get('templates', []):
                    record = TemplateRecord(**template_data)
                    self.templates[record.template_id] = record
                
                logger.info(f"Loaded {len(self.templates)} templates from database")
            except Exception as e:
                logger.error(f"Failed to load template database: {e}")
        else:
            self._initialize_default_templates()
    
    def _initialize_default_templates(self):
        """Initialize default template entries."""
        defaults = [
            ('basic_v1', 'Basic Professional', 'professional', ['ats-friendly', 'clean', 'single-column']),
            ('optimal_v1', 'Optimal Modern', 'modern', ['two-column', 'skills-sidebar', 'balanced']),
            ('premium_v1', 'Premium Executive', 'executive', ['leadership', 'visual', 'hybrid']),
            ('academic_v1', 'Academic & Research', 'academic', ['publications', 'research', 'detailed']),
            ('creative_v1', 'Creative Portfolio', 'creative', ['portfolio', 'visual', 'design']),
        ]
        
        for t_id, name, category, tags in defaults:
            self.templates[t_id] = TemplateRecord(
                template_id=t_id,
                name=name,
                category=category,
                version='1.0.0',
                content={},
                created_at=datetime.now().isoformat(),
                updated_at=datetime.now().isoformat(),
                tags=tags,
            )
        
        self._save_database()
    
    def _save_database(self):
        """Save template database to storage."""
        os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
        
        data = {
            'templates': [
                {
                    'template_id': t.template_id,
                    'name': t.name,
                    'category': t.category,
                    'version': t.version,
                    'content': t.content,
                    'created_at': t.created_at,
                    'updated_at': t.updated_at,
                    'use_count': t.use_count,
                    'is_custom': t.is_custom,
                    'tags': t.tags,
                }
                for t in self.templates.values()
            ],
            'updated_at': datetime.now().isoformat(),
        }
        
        with open(self.storage_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def get_template(self, template_id: str) -> Optional[TemplateRecord]:
        """Get a template by ID."""
        return self.templates.get(template_id)
    
    def list_templates(self, category: Optional[str] = None) -> List[TemplateRecord]:
        """List templates, optionally filtered by category."""
        if category:
            return [t for t in self.templates.values() if t.category == category]
        return list(self.templates.values())
    
    def save_template(self, record: TemplateRecord):
        """Save or update a template."""
        record.updated_at = datetime.now().isoformat()
        self.templates[record.template_id] = record
        self._save_database()
    
    def increment_use_count(self, template_id: str):
        """Increment the use count for a template."""
        if template_id in self.templates:
            self.templates[template_id].use_count += 1
            self._save_database()
    
    def get_popular_templates(self, limit: int = 5) -> List[TemplateRecord]:
        """Get most used templates."""
        sorted_templates = sorted(
            self.templates.values(),
            key=lambda t: t.use_count,
            reverse=True
        )
        return sorted_templates[:limit]