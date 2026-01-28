"""
ECHO Companion - Generation API Routes
Endpoints for image and video generation
"""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from loguru import logger

from app.api.deps import get_current_user, get_verified_user, get_job_queue
from app.models.user import User, SubscriptionTier
from app.schemas.generation import (
    ImageGenerationRequest,
    ImageGenerationResponse,
    VideoGenerationRequest,
    VideoGenerationResponse,
    JobStatusResponse,
    JobListResponse,
    JobStatus,
    JobType,
)
from app.workers.generation_worker import JobQueue
from app.core.config import settings


router = APIRouter(prefix="/generation", tags=["generation"])


# ============================================================
# HELPER FUNCTIONS
# ============================================================

async def _check_user_limits(user: User, job_type: JobType) -> bool:
    """Check if user has remaining generation quota."""
    # Get limits based on subscription
    if user.subscription_tier == SubscriptionTier.VIP:
        return True  # Unlimited
    
    if job_type == JobType.IMAGE:
        limit = (
            settings.PREMIUM_IMAGE_LIMIT 
            if user.is_premium 
            else settings.FREE_IMAGE_LIMIT
        )
    else:
        limit = (
            settings.PREMIUM_VIDEO_LIMIT 
            if user.is_premium 
            else settings.FREE_VIDEO_LIMIT
        )
    
    # TODO: Count today's generations from database
    # For now, return True
    return True


# ============================================================
# IMAGE GENERATION
# ============================================================

@router.post(
    "/image",
    response_model=ImageGenerationResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def generate_image(
    request: ImageGenerationRequest,
    current_user: User = Depends(get_verified_user),
    job_queue: JobQueue = Depends(get_job_queue),
) -> ImageGenerationResponse:
    """Queue an image generation job."""
    logger.info(f"Image generation request from user {current_user.id}")
    
    # Check user limits
    if not await _check_user_limits(current_user, JobType.IMAGE):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Image generation limit reached for your plan",
        )
    
    # Submit job
    job_id = await job_queue.submit_image_job(
        user_id=str(current_user.id),
        params=request.model_dump(),
    )
    
    return ImageGenerationResponse(
        job_id=job_id,
        status=JobStatus.QUEUED,
        message="Image generation job queued",
        estimated_time_seconds=30,
    )


@router.post(
    "/image/quick",
    response_model=ImageGenerationResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def generate_image_quick(
    gender: str = Query("female", description="Character gender"),
    style: str = Query("realistic", description="Image style"),
    current_user: User = Depends(get_verified_user),
    job_queue: JobQueue = Depends(get_job_queue),
) -> ImageGenerationResponse:
    """Quick image generation with minimal parameters."""
    # Build default prompt
    prompt = f"portrait of a beautiful {gender}, {style} style, high quality, 8k"
    
    request = ImageGenerationRequest(
        prompt=prompt,
        style=style,
    )
    
    return await generate_image(request, current_user, job_queue)


# ============================================================
# VIDEO GENERATION
# ============================================================

@router.post(
    "/video",
    response_model=VideoGenerationResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def generate_video(
    request: VideoGenerationRequest,
    current_user: User = Depends(get_verified_user),
    job_queue: JobQueue = Depends(get_job_queue),
) -> VideoGenerationResponse:
    """Queue a video generation job."""
    logger.info(f"Video generation request from user {current_user.id}")
    
    # Check user limits
    if not await _check_user_limits(current_user, JobType.VIDEO):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Video generation limit reached for your plan",
        )
    
    # Submit job
    job_id = await job_queue.submit_video_job(
        user_id=str(current_user.id),
        params=request.model_dump(),
    )
    
    return VideoGenerationResponse(
        job_id=job_id,
        status=JobStatus.QUEUED,
        message="Video generation job queued",
        estimated_time_seconds=120,
    )


# ============================================================
# JOB STATUS
# ============================================================

@router.get("/jobs/{job_id}", response_model=JobStatusResponse)
async def get_job_status(
    job_id: str,
    current_user: User = Depends(get_current_user),
    job_queue: JobQueue = Depends(get_job_queue),
) -> JobStatusResponse:
    """Get the status of a generation job."""
    job = await job_queue.get_job_status(job_id)
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found",
        )
    
    # Verify ownership
    if job.get("user_id") != str(current_user.id) and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this job",
        )
    
    # Get result if completed
    result = None
    if job.get("status") == JobStatus.COMPLETED.value:
        result = await job_queue.get_job_result(job_id)
    
    return JobStatusResponse(
        job_id=job_id,
        job_type=JobType(job.get("job_type")),
        status=JobStatus(job.get("status")),
        progress=job.get("progress"),
        message=job.get("message"),
        result_url=result.get("video_url") or result.get("image_url") if result else None,
        thumbnail_url=result.get("thumbnail_url") if result else None,
        created_at=job.get("created_at"),
        started_at=job.get("started_at"),
        completed_at=job.get("completed_at"),
        error_message=job.get("error_message"),
    )


@router.get("/jobs", response_model=JobListResponse)
async def list_jobs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    job_type: Optional[JobType] = None,
    current_user: User = Depends(get_current_user),
    job_queue: JobQueue = Depends(get_job_queue),
) -> JobListResponse:
    """List user's generation jobs."""
    jobs = await job_queue.get_user_jobs(
        user_id=str(current_user.id),
        limit=page_size,
    )
    
    # Filter by type if specified
    if job_type:
        jobs = [j for j in jobs if j.get("job_type") == job_type.value]
    
    # Convert to response models
    job_responses = []
    for job in jobs:
        job_responses.append(JobStatusResponse(
            job_id=job["job_id"],
            job_type=JobType(job["job_type"]),
            status=JobStatus(job["status"]),
            progress=job.get("progress"),
            created_at=job["created_at"],
            started_at=job.get("started_at"),
            completed_at=job.get("completed_at"),
            error_message=job.get("error_message"),
        ))
    
    return JobListResponse(
        jobs=job_responses,
        total=len(job_responses),
        page=page,
        page_size=page_size,
    )
