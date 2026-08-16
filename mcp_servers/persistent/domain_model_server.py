"""
CV Architect Pro - Domain Model Server
Persistent MCP server for managing fine-tuned domain models.

Handles:
- Model registration and versioning
- Domain-specific model selection
- Model performance tracking
- Model update scheduling
- Fallback chain management
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class ModelStatus(Enum):
    ACTIVE = "active"
    TRAINING = "training"
    DEPRECATED = "deprecated"
    FAILED = "failed"


@dataclass
class DomainModel:
    """Metadata for a domain-specific model."""
    model_id: str
    domain: str
    version: str
    status: ModelStatus
    base_model: str
    training_dataset: str
    accuracy: float
    f1_score: float
    trained_at: str
    last_used_at: Optional[str] = None
    use_count: int = 0
    fallback_model: Optional[str] = None


class DomainModelServer:
    """
    Persistent MCP server for domain model management.
    
    Maintains a registry of fine-tuned models for each industry domain,
    tracks performance metrics, and manages model lifecycle.
    """
    
    def __init__(self, storage_path: Optional[str] = None):
        """
        Initialize the Domain Model Server.
        
        Args:
            storage_path: Path to model registry storage
        """
        self.storage_path = storage_path or os.path.join(
            os.path.dirname(__file__), '..', '..', 'models', 'registry.json'
        )
        self.models: Dict[str, DomainModel] = {}
        self._load_registry()
    
    def _load_registry(self):
        """Load model registry from storage."""
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r') as f:
                    data = json.load(f)
                
                for model_data in data.get('models', []):
                    model = DomainModel(**model_data)
                    self.models[model.model_id] = model
                
                logger.info(f"Loaded {len(self.models)} models from registry")
            except Exception as e:
                logger.error(f"Failed to load model registry: {e}")
        else:
            logger.info("No existing model registry found, starting fresh")
            self._initialize_default_models()
    
    def _initialize_default_models(self):
        """Initialize default model entries for each domain."""
        domains = ['medical', 'legal', 'engineering', 'business', 'pr', 'academic', 'general']
        
        for domain in domains:
            model_id = f"{domain}_v1.0.0"
            self.models[model_id] = DomainModel(
                model_id=model_id,
                domain=domain,
                version='1.0.0',
                status=ModelStatus.ACTIVE,
                base_model='gemini-2.5-flash',
                training_dataset=f'{domain}_resumes_v1',
                accuracy=0.85,
                f1_score=0.83,
                trained_at=datetime.now().isoformat(),
                fallback_model='general_v1.0.0' if domain != 'general' else None,
            )
        
        self._save_registry()
    
    def _save_registry(self):
        """Save model registry to storage."""
        os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
        
        data = {
            'models': [
                {
                    'model_id': m.model_id,
                    'domain': m.domain,
                    'version': m.version,
                    'status': m.status.value,
                    'base_model': m.base_model,
                    'training_dataset': m.training_dataset,
                    'accuracy': m.accuracy,
                    'f1_score': m.f1_score,
                    'trained_at': m.trained_at,
                    'last_used_at': m.last_used_at,
                    'use_count': m.use_count,
                    'fallback_model': m.fallback_model,
                }
                for m in self.models.values()
            ],
            'updated_at': datetime.now().isoformat(),
        }
        
        with open(self.storage_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def get_model(self, domain: str) -> Optional[DomainModel]:
        """Get the active model for a domain."""
        domain_lower = domain.lower().replace('resumeagent', '').replace('_', '')
        
        # Find active model for domain
        for model in self.models.values():
            if model.domain in domain_lower or domain_lower in model.domain:
                if model.status == ModelStatus.ACTIVE:
                    model.last_used_at = datetime.now().isoformat()
                    model.use_count += 1
                    self._save_registry()
                    return model
        
        # Fallback to general
        return self.get_fallback_model()
    
    def get_fallback_model(self) -> Optional[DomainModel]:
        """Get the general fallback model."""
        for model in self.models.values():
            if model.domain == 'general' and model.status == ModelStatus.ACTIVE:
                return model
        return None
    
    def register_model(self, model: DomainModel):
        """Register a new model or update existing."""
        self.models[model.model_id] = model
        self._save_registry()
        logger.info(f"Registered model: {model.model_id}")
    
    def list_models(self, domain: Optional[str] = None) -> List[DomainModel]:
        """List all models, optionally filtered by domain."""
        if domain:
            return [m for m in self.models.values() if domain.lower() in m.domain.lower()]
        return list(self.models.values())
    
    def get_model_stats(self) -> Dict[str, Any]:
        """Get statistics about all models."""
        active = sum(1 for m in self.models.values() if m.status == ModelStatus.ACTIVE)
        training = sum(1 for m in self.models.values() if m.status == ModelStatus.TRAINING)
        
        return {
            'total_models': len(self.models),
            'active_models': active,
            'training_models': training,
            'domains_covered': len(set(m.domain for m in self.models.values())),
            'total_use_count': sum(m.use_count for m in self.models.values()),
            'average_accuracy': sum(m.accuracy for m in self.models.values()) / max(len(self.models), 1),
        }