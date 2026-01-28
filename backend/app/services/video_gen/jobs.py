"""
Video Generation Job Models
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional
import uuid

class JobStatus(Enum):
    PENDING = "pending"
    GENERATING = "generating"
    POST_PROCESSING = "post_processing"
    COMPLETED = "completed"
    FAILED = "failed"

@dataclass
class VideoJob:
    """Single video generation job"""
    prompt: str
    duration: int = 10
    style: str = "cinematic"
    api_provider: str = "grok"
    priority: int = 5
    job_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    status: JobStatus = JobStatus.PENDING
    video_url: Optional[str] = None
    local_path: Optional[str] = None
    error: Optional[str] = None
    metadata: dict = field(default_factory=dict)

@dataclass
class VideoProject:
    """Multi-clip video project"""
    name: str
    scenes: list[VideoJob]
    style_guide: dict = field(default_factory=dict)
    output_settings: dict = field(default_factory=dict)
    project_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    status: str = "pending"
    final_video: Optional[str] = None
