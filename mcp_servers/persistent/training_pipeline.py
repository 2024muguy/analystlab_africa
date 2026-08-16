"""
CV Architect Pro - Training Pipeline Server
Persistent MCP server for managing domain-specific dataset training.

Handles:
- Dataset registration and versioning
- Training job scheduling and monitoring
- Model evaluation and validation
- Training metrics tracking
- Dataset preprocessing workflows
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class TrainingStatus(Enum):
    QUEUED = "queued"
    PREPROCESSING = "preprocessing"
    TRAINING = "training"
    EVALUATING = "evaluating"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class TrainingJob:
    """A training job for fine-tuning a domain model."""
    job_id: str
    domain: str
    dataset_path: str
    status: TrainingStatus
    created_at: str
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    metrics: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None


class TrainingPipelineServer:
    """
    Persistent MCP server for training pipeline management.
    
    Manages the lifecycle of domain-specific model training,
    from dataset preprocessing to model evaluation.
    """
    
    def __init__(self, storage_path: Optional[str] = None):
        """Initialize the Training Pipeline Server."""
        self.storage_path = storage_path or os.path.join(
            os.path.dirname(__file__), '..', '..', 'data', 'training_jobs.json'
        )
        self.jobs: Dict[str, TrainingJob] = {}
        self._load_jobs()
    
    def _load_jobs(self):
        """Load training jobs from storage."""
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r') as f:
                    data = json.load(f)
                
                for job_data in data.get('jobs', []):
                    job_data['status'] = TrainingStatus(job_data['status'])
                    job = TrainingJob(**job_data)
                    self.jobs[job.job_id] = job
                
                logger.info(f"Loaded {len(self.jobs)} training jobs")
            except Exception as e:
                logger.error(f"Failed to load training jobs: {e}")
    
    def _save_jobs(self):
        """Save training jobs to storage."""
        os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
        
        data = {
            'jobs': [
                {
                    'job_id': j.job_id,
                    'domain': j.domain,
                    'dataset_path': j.dataset_path,
                    'status': j.status.value,
                    'created_at': j.created_at,
                    'started_at': j.started_at,
                    'completed_at': j.completed_at,
                    'metrics': j.metrics,
                    'error': j.error,
                }
                for j in self.jobs.values()
            ],
            'updated_at': datetime.now().isoformat(),
        }
        
        with open(self.storage_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def create_job(self, domain: str, dataset_path: str) -> TrainingJob:
        """Create a new training job."""
        job_id = f"train_{domain}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        job = TrainingJob(
            job_id=job_id,
            domain=domain,
            dataset_path=dataset_path,
            status=TrainingStatus.QUEUED,
            created_at=datetime.now().isoformat(),
        )
        
        self.jobs[job_id] = job
        self._save_jobs()
        
        logger.info(f"Created training job: {job_id}")
        return job
    
    def update_job_status(
        self,
        job_id: str,
        status: TrainingStatus,
        metrics: Optional[Dict[str, Any]] = None,
        error: Optional[str] = None,
    ):
        """Update the status of a training job."""
        if job_id in self.jobs:
            job = self.jobs[job_id]
            job.status = status
            
            if status == TrainingStatus.TRAINING and not job.started_at:
                job.started_at = datetime.now().isoformat()
            
            if status == TrainingStatus.COMPLETED:
                job.completed_at = datetime.now().isoformat()
            
            if metrics:
                job.metrics.update(metrics)
            
            if error:
                job.error = error
            
            self._save_jobs()
    
    def get_job(self, job_id: str) -> Optional[TrainingJob]:
        """Get a training job by ID."""
        return self.jobs.get(job_id)
    
    def list_jobs(
        self, domain: Optional[str] = None, status: Optional[TrainingStatus] = None
    ) -> List[TrainingJob]:
        """List training jobs with optional filters."""
        jobs = list(self.jobs.values())
        
        if domain:
            jobs = [j for j in jobs if j.domain == domain]
        
        if status:
            jobs = [j for j in jobs if j.status == status]
        
        return sorted(jobs, key=lambda j: j.created_at, reverse=True)
    
    def get_domain_training_status(self) -> Dict[str, Any]:
        """Get training status for all domains."""
        domains = {}
        
        for job in self.jobs.values():
            if job.domain not in domains:
                domains[job.domain] = {
                    'latest_job': None,
                    'latest_status': None,
                    'total_jobs': 0,
                    'completed_jobs': 0,
                    'failed_jobs': 0,
                }
            
            domain_stats = domains[job.domain]
            domain_stats['total_jobs'] += 1
            
            if job.status == TrainingStatus.COMPLETED:
                domain_stats['completed_jobs'] += 1
            elif job.status == TrainingStatus.FAILED:
                domain_stats['failed_jobs'] += 1
            
            if not domain_stats['latest_job'] or job.created_at > domain_stats['latest_job']:
                domain_stats['latest_job'] = job.job_id
                domain_stats['latest_status'] = job.status.value
        
        return domains