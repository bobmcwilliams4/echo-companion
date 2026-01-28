"""
ECHO Companion - AI Video Generation API Routes
Ultimate Guide to AI Video Generation 2026 Integration

Multi-provider video generation with:
- 9 AI providers (Grok/Kie, Veo 3.1, Sora 2, Nano Banana, InVideo, Runway, Stability, Pika, Luma)
- Video chaining (30+ clips for 30-minute content)
- FFmpeg xfade transitions
- Face detection (MediaPipe 468 landmarks)
- Face consistency enforcement
- Swarm-scale parallel pipelines
"""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks, status
from loguru import logger

from app.api.deps import get_current_user, get_job_queue, get_redis
from app.models.user import User
from app.schemas.ai_video import (
    # Enums
    VideoProvider,
    TransitionType,
    BlendMode,
    VideoQuality,
    FaceConsistencyMode,
    # Requests
    VideoClipRequest,
    ChainedVideoRequest,
    ExtendVideoRequest,
    BlendVideosRequest,
    MorphVideoRequest,
    FaceDetectionRequest,
    SwarmVideoRequest,
    # Responses
    VideoClipResponse,
    VideoClipResult,
    ChainedVideoResponse,
    ChainedVideoResult,
    ExtendVideoResponse,
    BlendVideoResponse,
    MorphVideoResponse,
    FaceDetectionResponse,
    FaceDetectionResult,
    DetectedFace,
    SwarmVideoResponse,
    AIVideoProvidersResponse,
    ProviderStatus,
    ProviderCapabilities,
    MonthlyUsageResponse,
    VideoGenerationCost,
)
from app.services.ai_video_generator import AIVideoGenerator, SwarmVideoPipeline, VideoProvider as ServiceProvider


router = APIRouter(prefix="/ai-video", tags=["ai-video"])

# Global generator instance (lazy loaded)
_generator: Optional[AIVideoGenerator] = None


def get_generator() -> AIVideoGenerator:
    """Get or create the AI video generator instance."""
    global _generator
    if _generator is None:
        _generator = AIVideoGenerator()
    return _generator


# ============================================================
# SINGLE CLIP GENERATION
# ============================================================

@router.post(
    "/clip",
    response_model=VideoClipResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def generate_clip(
    request: VideoClipRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    job_queue=Depends(get_job_queue),
) -> VideoClipResponse:
    """
    Generate a single AI video clip.
    
    Supports 9 providers with automatic selection based on requirements.
    
    **Providers & Max Duration:**
    - grok_kie: 15s
    - veo_3: 30s (Google Veo 3.1)
    - sora_2: 20s (OpenAI Sora 2)
    - nano_banana: 30s
    - invideo: 120s+
    - runway: 16s (Gen-3 Alpha)
    - stability: 4s
    - pika: 3s
    - luma: 5s (Dream Machine)
    """
    logger.info(f"AI video clip request from user {current_user.id}: provider={request.provider}")
    
    # Check user limits
    if not await _check_user_video_limits(current_user, request.duration_seconds):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Monthly video generation limit reached",
        )
    
    # Estimate generation time based on provider and duration
    estimated_seconds = _estimate_generation_time(request.provider, request.duration_seconds)
    
    # Submit job to queue
    job_id = await job_queue.submit_job(
        job_type="ai_video_clip",
        user_id=str(current_user.id),
        params=request.model_dump(),
    )
    
    return VideoClipResponse(
        job_id=job_id,
        status="queued",
        message=f"AI video generation queued with {request.provider} provider",
        estimated_time_seconds=estimated_seconds,
    )


@router.post(
    "/clip/sync",
    response_model=VideoClipResponse,
)
async def generate_clip_sync(
    request: VideoClipRequest,
    current_user: User = Depends(get_current_user),
) -> VideoClipResponse:
    """
    Generate a single AI video clip synchronously (blocking).
    
    **Warning:** This endpoint waits for generation to complete.
    Use for short clips (< 5 seconds) only.
    """
    logger.info(f"Sync AI video clip request from user {current_user.id}")
    
    if request.duration_seconds > 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sync generation only supports clips up to 10 seconds. Use async endpoint for longer videos.",
        )
    
    generator = get_generator()
    
    try:
        # Convert string provider to enum if needed
        provider = ServiceProvider(request.provider) if request.provider != "auto" else None
        
        result = await generator.generate_clip(
            prompt=request.prompt,
            provider=provider,
            source_image=request.source_image_url,
            duration_seconds=request.duration_seconds,
            width=request.width,
            height=request.height,
            fps=request.fps,
        )
        
        return VideoClipResponse(
            job_id=result.get("clip_id", "sync"),
            status="completed",
            message="Video generated successfully",
            result=VideoClipResult(
                clip_id=result.get("clip_id", "sync"),
                video_url=result["video_url"],
                thumbnail_url=result.get("thumbnail_url"),
                provider=result["provider"],
                duration_seconds=result["duration_seconds"],
                width=result["width"],
                height=result["height"],
                fps=result["fps"],
                prompt=request.prompt,
                seed=result.get("seed", -1),
                generation_time_seconds=result.get("generation_time", 0),
                cost_estimate=result.get("cost"),
                created_at=result.get("created_at"),
            ),
        )
    except Exception as e:
        logger.error(f"Sync video generation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Video generation failed: {str(e)}",
        )


# ============================================================
# CHAINED VIDEO GENERATION
# ============================================================

@router.post(
    "/chain",
    response_model=ChainedVideoResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def generate_chained_video(
    request: ChainedVideoRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    job_queue=Depends(get_job_queue),
) -> ChainedVideoResponse:
    """
    Generate a chained video from multiple clips.
    
    Supports up to 50 clips stitched together with FFmpeg xfade transitions.
    Each clip can use a different provider and settings.
    
    **Example: 30-minute video**
    - Use 60x 30-second clips from Veo 3.1 or Nano Banana
    - Apply fade transitions between clips
    - Enable face consistency for character continuity
    
    **Transitions Available:**
    fade, fadeblack, fadewhite, dissolve, wipeleft, wiperight, 
    slideleft, slideright, circlecrop, circleclose, circleopen, etc.
    """
    logger.info(f"Chained video request from user {current_user.id}: {len(request.clips)} clips")
    
    # Calculate total duration
    total_duration = sum(clip.duration_seconds for clip in request.clips)
    
    # Check user limits
    if not await _check_user_video_limits(current_user, total_duration):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Monthly video limit exceeded. Requested: {total_duration}s",
        )
    
    # Estimate time (parallel generation + stitching)
    estimated_seconds = int(total_duration * 2) + len(request.clips) * 5  # rough estimate
    
    job_id = await job_queue.submit_job(
        job_type="ai_video_chain",
        user_id=str(current_user.id),
        params=request.model_dump(),
    )
    
    return ChainedVideoResponse(
        job_id=job_id,
        status="queued",
        message=f"Chained video with {len(request.clips)} clips queued",
        estimated_time_seconds=estimated_seconds,
    )


# ============================================================
# VIDEO EXTENSION
# ============================================================

@router.post(
    "/extend",
    response_model=ExtendVideoResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def extend_video(
    request: ExtendVideoRequest,
    current_user: User = Depends(get_current_user),
    job_queue=Depends(get_job_queue),
) -> ExtendVideoResponse:
    """
    Extend an existing video with AI generation.
    
    Can extend forward, backward, or both directions.
    Uses the last/first frame as a reference for seamless continuation.
    """
    logger.info(f"Video extension request from user {current_user.id}")
    
    if not await _check_user_video_limits(current_user, request.extend_seconds):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Monthly video limit exceeded",
        )
    
    job_id = await job_queue.submit_job(
        job_type="ai_video_extend",
        user_id=str(current_user.id),
        params=request.model_dump(),
    )
    
    return ExtendVideoResponse(
        job_id=job_id,
        status="queued",
        message=f"Video extension ({request.extend_direction}) queued",
    )


# ============================================================
# VIDEO EFFECTS (BLEND, MORPH)
# ============================================================

@router.post(
    "/blend",
    response_model=BlendVideoResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def blend_videos(
    request: BlendVideosRequest,
    current_user: User = Depends(get_current_user),
    job_queue=Depends(get_job_queue),
) -> BlendVideoResponse:
    """
    Blend two videos together using FFmpeg blend filters.
    
    **Blend Modes:**
    - overlay: Overlays video2 on video1
    - multiply: Multiplies pixel values (darkening)
    - screen: Inverse multiply (lightening)
    - difference: Shows difference between videos
    - addition: Adds pixel values (brightening)
    """
    logger.info(f"Video blend request from user {current_user.id}: mode={request.blend_mode}")
    
    job_id = await job_queue.submit_job(
        job_type="ai_video_blend",
        user_id=str(current_user.id),
        params=request.model_dump(),
    )
    
    return BlendVideoResponse(
        job_id=job_id,
        status="queued",
        message=f"Video blend ({request.blend_mode}) queued",
    )


@router.post(
    "/morph",
    response_model=MorphVideoResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def create_morph(
    request: MorphVideoRequest,
    current_user: User = Depends(get_current_user),
    job_queue=Depends(get_job_queue),
) -> MorphVideoResponse:
    """
    Create a morphing effect between two frames/images.
    
    Uses FFmpeg minterpolate filter for smooth frame interpolation.
    Great for creating smooth transitions between characters or scenes.
    """
    logger.info(f"Morph request from user {current_user.id}")
    
    job_id = await job_queue.submit_job(
        job_type="ai_video_morph",
        user_id=str(current_user.id),
        params=request.model_dump(),
    )
    
    return MorphVideoResponse(
        job_id=job_id,
        status="queued",
        message="Morph generation queued",
    )


# ============================================================
# FACE DETECTION & CONSISTENCY
# ============================================================

@router.post(
    "/face/detect",
    response_model=FaceDetectionResponse,
)
async def detect_faces(
    request: FaceDetectionRequest,
    current_user: User = Depends(get_current_user),
) -> FaceDetectionResponse:
    """
    Detect faces in an image using MediaPipe.
    
    Returns 468-point facial landmarks for each detected face.
    Landmarks include detailed eye, nose, mouth, and contour points.
    """
    logger.info(f"Face detection request from user {current_user.id}")
    
    generator = get_generator()
    
    try:
        # Download and process image
        import httpx
        async with httpx.AsyncClient() as client:
            response = await client.get(request.image_url)
            image_bytes = response.content
        
        # Detect faces
        faces_data = await generator.detect_faces(
            image_bytes,
            max_faces=request.max_faces,
        )
        
        detected_faces = []
        for i, face in enumerate(faces_data):
            landmarks = None
            if request.include_landmarks and "landmarks" in face:
                from app.schemas.ai_video import FaceLandmark
                landmarks = [
                    FaceLandmark(x=lm["x"], y=lm["y"], z=lm.get("z"))
                    for lm in face["landmarks"]
                ]
            
            detected_faces.append(DetectedFace(
                face_id=i,
                bounding_box=face["bounding_box"],
                confidence=face["confidence"],
                landmarks=landmarks,
                face_center=face["center"],
                face_angle=face.get("angle"),
            ))
        
        return FaceDetectionResponse(
            success=True,
            result=FaceDetectionResult(
                image_url=request.image_url,
                faces_detected=len(detected_faces),
                faces=detected_faces,
                processing_time_seconds=faces_data[0].get("processing_time", 0) if faces_data else 0,
            ),
        )
    except Exception as e:
        logger.error(f"Face detection failed: {e}")
        return FaceDetectionResponse(
            success=False,
            error=str(e),
        )


# ============================================================
# SWARM PARALLEL GENERATION
# ============================================================

@router.post(
    "/swarm",
    response_model=SwarmVideoResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def generate_swarm_videos(
    request: SwarmVideoRequest,
    current_user: User = Depends(get_current_user),
    job_queue=Depends(get_job_queue),
) -> SwarmVideoResponse:
    """
    Generate multiple videos in parallel using swarm pipeline.
    
    Ideal for:
    - Batch content generation
    - A/B testing different prompts
    - Generating video variations
    
    Uses concurrent workers (up to max_concurrent) for parallel generation.
    """
    logger.info(f"Swarm video request from user {current_user.id}: {len(request.prompts)} prompts")
    
    # Calculate total duration
    total_duration = len(request.prompts) * request.duration_seconds
    
    if not await _check_user_video_limits(current_user, total_duration):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Monthly limit exceeded. Requested: {total_duration}s",
        )
    
    # Estimate time (parallel generation)
    estimated_seconds = int(
        (len(request.prompts) / request.max_concurrent) * request.duration_seconds * 1.5
    )
    
    job_id = await job_queue.submit_job(
        job_type="ai_video_swarm",
        user_id=str(current_user.id),
        params=request.model_dump(),
    )
    
    return SwarmVideoResponse(
        job_id=job_id,
        status="queued",
        message=f"Swarm generation of {len(request.prompts)} videos queued",
        estimated_time_seconds=estimated_seconds,
    )


# ============================================================
# PROVIDER STATUS & INFO
# ============================================================

@router.get(
    "/providers",
    response_model=AIVideoProvidersResponse,
)
async def get_providers_status(
    current_user: User = Depends(get_current_user),
) -> AIVideoProvidersResponse:
    """
    Get status of all AI video providers.
    
    Returns availability, queue length, and capabilities for each provider.
    """
    generator = get_generator()
    
    # Define provider capabilities
    provider_caps = [
        ProviderCapabilities(
            provider="grok_kie",
            max_duration_seconds=15,
            max_resolution="1920x1080",
            supports_image_to_video=True,
            supports_video_extension=True,
            supports_audio=False,
            api_cost_per_second=0.05,
            average_generation_time_seconds=30,
        ),
        ProviderCapabilities(
            provider="veo_3",
            max_duration_seconds=30,
            max_resolution="1920x1080",
            supports_image_to_video=True,
            supports_video_extension=True,
            supports_audio=True,
            api_cost_per_second=0.08,
            average_generation_time_seconds=45,
        ),
        ProviderCapabilities(
            provider="sora_2",
            max_duration_seconds=20,
            max_resolution="1920x1080",
            supports_image_to_video=True,
            supports_video_extension=True,
            supports_audio=True,
            api_cost_per_second=0.10,
            average_generation_time_seconds=60,
        ),
        ProviderCapabilities(
            provider="nano_banana",
            max_duration_seconds=30,
            max_resolution="1920x1080",
            supports_image_to_video=True,
            supports_video_extension=False,
            supports_audio=False,
            api_cost_per_second=0.04,
            average_generation_time_seconds=40,
        ),
        ProviderCapabilities(
            provider="invideo",
            max_duration_seconds=180,
            max_resolution="1920x1080",
            supports_image_to_video=False,
            supports_video_extension=False,
            supports_audio=True,
            api_cost_per_second=0.03,
            average_generation_time_seconds=120,
        ),
        ProviderCapabilities(
            provider="runway",
            max_duration_seconds=16,
            max_resolution="1920x1080",
            supports_image_to_video=True,
            supports_video_extension=True,
            supports_audio=False,
            api_cost_per_second=0.05,
            average_generation_time_seconds=20,
        ),
        ProviderCapabilities(
            provider="stability",
            max_duration_seconds=4,
            max_resolution="1024x576",
            supports_image_to_video=True,
            supports_video_extension=False,
            supports_audio=False,
            api_cost_per_second=0.02,
            average_generation_time_seconds=15,
        ),
        ProviderCapabilities(
            provider="pika",
            max_duration_seconds=3,
            max_resolution="1920x1080",
            supports_image_to_video=True,
            supports_video_extension=True,
            supports_audio=False,
            api_cost_per_second=0.03,
            average_generation_time_seconds=10,
        ),
        ProviderCapabilities(
            provider="luma",
            max_duration_seconds=5,
            max_resolution="1920x1080",
            supports_image_to_video=True,
            supports_video_extension=True,
            supports_audio=False,
            api_cost_per_second=0.04,
            average_generation_time_seconds=25,
        ),
    ]
    
    # Build provider status
    providers = []
    available_count = 0
    
    for caps in provider_caps:
        # Check if provider is available (you'd implement real health checks)
        available = True  # Placeholder - implement real availability check
        if available:
            available_count += 1
        
        providers.append(ProviderStatus(
            provider=caps.provider,
            available=available,
            queue_length=0,  # Would come from job queue
            average_wait_seconds=caps.average_generation_time_seconds,
            health_score=1.0 if available else 0.0,
            capabilities=caps,
        ))
    
    # Recommend based on availability and cost
    recommended = "veo_3" if available_count > 0 else "none"
    
    return AIVideoProvidersResponse(
        providers=providers,
        recommended_provider=recommended,
        total_available=available_count,
    )


@router.get(
    "/providers/{provider}/capabilities",
    response_model=ProviderCapabilities,
)
async def get_provider_capabilities(
    provider: VideoProvider,
    current_user: User = Depends(get_current_user),
) -> ProviderCapabilities:
    """Get detailed capabilities for a specific provider."""
    
    caps_map = {
        "grok_kie": ProviderCapabilities(
            provider="grok_kie",
            max_duration_seconds=15,
            max_resolution="1920x1080",
            supports_image_to_video=True,
            supports_video_extension=True,
            supports_audio=False,
            api_cost_per_second=0.05,
            average_generation_time_seconds=30,
        ),
        "veo_3": ProviderCapabilities(
            provider="veo_3",
            max_duration_seconds=30,
            max_resolution="1920x1080",
            supports_image_to_video=True,
            supports_video_extension=True,
            supports_audio=True,
            api_cost_per_second=0.08,
            average_generation_time_seconds=45,
        ),
        # Add other providers...
    }
    
    if provider.value not in caps_map:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Unknown provider: {provider}",
        )
    
    return caps_map[provider.value]


# ============================================================
# USAGE & COST TRACKING
# ============================================================

@router.get(
    "/usage",
    response_model=MonthlyUsageResponse,
)
async def get_usage(
    current_user: User = Depends(get_current_user),
    redis=Depends(get_redis),
) -> MonthlyUsageResponse:
    """
    Get current month's video generation usage.
    
    Includes generation counts, duration, and cost breakdown by provider.
    """
    from datetime import datetime
    
    month = datetime.now().strftime("%Y-%m")
    
    # Get usage from Redis/DB (implement actual tracking)
    usage_key = f"ai_video_usage:{current_user.id}:{month}"
    
    # Placeholder values - implement real usage tracking
    return MonthlyUsageResponse(
        user_id=str(current_user.id),
        month=month,
        clips_generated=0,
        chains_generated=0,
        total_duration_seconds=0.0,
        total_cost=0.0,
        cost_by_provider={},
        monthly_limit_seconds=3600.0,  # 1 hour default
        remaining_seconds=3600.0,
    )


@router.get(
    "/usage/estimate",
    response_model=VideoGenerationCost,
)
async def estimate_cost(
    provider: VideoProvider = Query(...),
    duration_seconds: float = Query(..., ge=1, le=300),
    width: int = Query(1920),
    height: int = Query(1080),
    current_user: User = Depends(get_current_user),
) -> VideoGenerationCost:
    """
    Estimate cost for a video generation request.
    
    Useful for budgeting before submitting generation jobs.
    """
    # Cost per second by provider
    cost_rates = {
        "grok_kie": 0.05,
        "veo_3": 0.08,
        "sora_2": 0.10,
        "nano_banana": 0.04,
        "invideo": 0.03,
        "runway": 0.05,
        "stability": 0.02,
        "pika": 0.03,
        "luma": 0.04,
    }
    
    rate = cost_rates.get(provider.value, 0.05)
    api_cost = duration_seconds * rate
    
    # Compute cost based on resolution
    pixels = width * height
    compute_cost = (pixels / 1_000_000) * 0.01 * duration_seconds
    
    # Storage cost
    storage_cost = duration_seconds * 0.001
    
    return VideoGenerationCost(
        provider=provider.value,
        duration_seconds=duration_seconds,
        resolution=f"{width}x{height}",
        compute_cost=round(compute_cost, 4),
        api_cost=round(api_cost, 4),
        storage_cost=round(storage_cost, 4),
        total_cost=round(api_cost + compute_cost + storage_cost, 4),
        currency="USD",
    )


# ============================================================
# HELPER FUNCTIONS
# ============================================================

async def _check_user_video_limits(user: User, duration_seconds: float) -> bool:
    """
    Check if user has remaining quota for video generation.
    
    Returns True if user can generate, False if limit reached.
    """
    # Get user's monthly limit (from subscription tier)
    monthly_limit = getattr(user, "video_seconds_per_month", 3600)  # Default 1 hour
    used = getattr(user, "video_seconds_used_this_month", 0)
    
    return (used + duration_seconds) <= monthly_limit


def _estimate_generation_time(provider: str, duration_seconds: float) -> int:
    """Estimate generation time based on provider and clip duration."""
    
    # Base time multipliers by provider
    multipliers = {
        "grok_kie": 2.0,
        "veo_3": 1.5,
        "sora_2": 3.0,
        "nano_banana": 1.3,
        "invideo": 0.7,
        "runway": 1.25,
        "stability": 3.5,
        "pika": 3.0,
        "luma": 5.0,
        "auto": 2.0,
    }
    
    multiplier = multipliers.get(provider, 2.0)
    base_time = duration_seconds * multiplier
    
    # Add overhead for processing
    return int(base_time + 10)
