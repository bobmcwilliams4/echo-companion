"""
ECHO Companion - Generation Schemas
Request/Response models for image and video generation
"""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class JobStatus(str, Enum):
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class JobType(str, Enum):
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"


# ============================================================
# IMAGE GENERATION
# ============================================================

class ImageGenerationRequest(BaseModel):
    """Request to generate an image."""
    
    prompt: str = Field(..., min_length=1, max_length=2000)
    negative_prompt: Optional[str] = Field(None, max_length=1000)
    
    character_id: Optional[UUID] = None
    
    width: int = Field(default=512, ge=256, le=2048)
    height: int = Field(default=768, ge=256, le=2048)
    
    steps: int = Field(default=30, ge=10, le=100)
    cfg_scale: float = Field(default=7.0, ge=1.0, le=20.0)
    seed: Optional[int] = None
    
    style: str = Field(default="realistic")
    nsfw: bool = Field(default=False)


class ImageGenerationResponse(BaseModel):
    """Response for image generation request."""
    
    job_id: str
    status: JobStatus
    message: str
    estimated_time_seconds: Optional[int] = None


class ImageGenerationResult(BaseModel):
    """Final result of image generation."""
    
    job_id: str
    status: JobStatus
    
    image_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    
    width: Optional[int] = None
    height: Optional[int] = None
    seed: Optional[int] = None
    
    generation_time_seconds: Optional[float] = None
    error_message: Optional[str] = None


# ============================================================
# VIDEO GENERATION
# ============================================================

class VideoGenerationRequest(BaseModel):
    """Request to generate a video with lip-sync."""
    
    text: str = Field(..., min_length=1, max_length=5000)
    
    character_id: Optional[UUID] = None
    image_url: Optional[str] = None
    
    voice_id: Optional[str] = None
    voice_settings: Optional[dict] = None
    
    duration_max: int = Field(default=60, ge=5, le=300)
    fps: int = Field(default=25, ge=15, le=60)
    
    output_format: str = Field(default="mp4")


class VideoGenerationResponse(BaseModel):
    """Response for video generation request."""
    
    job_id: str
    status: JobStatus
    message: str
    estimated_time_seconds: Optional[int] = None


class VideoGenerationResult(BaseModel):
    """Final result of video generation."""
    
    job_id: str
    status: JobStatus
    
    video_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    audio_url: Optional[str] = None
    
    duration_seconds: Optional[float] = None
    file_size_bytes: Optional[int] = None
    
    generation_time_seconds: Optional[float] = None
    error_message: Optional[str] = None


# ============================================================
# JOB STATUS
# ============================================================

class JobStatusResponse(BaseModel):
    """Response for job status query."""
    
    job_id: str
    job_type: JobType
    status: JobStatus
    
    progress: Optional[float] = Field(None, ge=0.0, le=1.0)
    message: Optional[str] = None
    
    result_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    error_message: Optional[str] = None


class JobListResponse(BaseModel):
    """Response for listing jobs."""
    
    jobs: list[JobStatusResponse]
    total: int
    page: int
    page_size: int
