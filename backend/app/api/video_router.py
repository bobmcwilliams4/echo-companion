"""
Video Generation API Routes
ECHO OMEGA PRIME - Authority 11.0

Endpoints:
- POST /api/video/generate - Generate single clip
- POST /api/video/extend - Extend existing video
- POST /api/video/chain - Chain multiple scenes
- POST /api/video/blend - Blend videos with transitions
- GET /api/video/{video_id} - Get video status/info
- GET /api/video/list - List all videos
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from pathlib import Path
from typing import List, Optional
from loguru import logger
import os

from ..services.video import (
    VideoGenerationService,
    GenerateRequest,
    ExtendRequest,
    ChainRequest,
    BlendRequest,
    VideoResponse,
    get_video_service
)

router = APIRouter(prefix="/api/video", tags=["video"])

# Initialize service with API keys from environment
API_KEYS = {
    "grok": os.getenv("GROK_API_KEY", ""),
    "replicate": os.getenv("REPLICATE_API_TOKEN", ""),
    "openai": os.getenv("OPENAI_API_KEY", ""),
}

OUTPUT_DIR = Path("P:/SOVEREIGN_APPS/EchoCompanion/outputs/videos")


def get_service() -> VideoGenerationService:
    """Get video service instance."""
    return get_video_service(
        output_dir=str(OUTPUT_DIR),
        api_keys=API_KEYS
    )


# ============================================================================
# GENERATION ENDPOINTS
# ============================================================================

@router.post("/generate", response_model=VideoResponse)
async def generate_video(
    request: GenerateRequest,
    background_tasks: BackgroundTasks
) -> VideoResponse:
    """
    Generate a single video clip from prompt.
    
    - **prompt**: Description of the video (5-2000 chars)
    - **duration**: Length in seconds (5-30)
    - **aspect_ratio**: 16:9, 9:16, or 1:1
    - **model**: grok, veo, sora, runway, or replicate
    - **seed**: Optional seed for reproducibility
    """
    try:
        service = get_service()
        result = await service.generate(request)
        logger.info(f"Generated video: {result.video_id} | Status: {result.status}")
        return result
    except Exception as e:
        logger.error(f"Generate failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/extend", response_model=VideoResponse)
async def extend_video(request: ExtendRequest) -> VideoResponse:
    """
    Extend an existing video with additional content.
    
    - **video_id**: ID of the video to extend
    - **prompt**: Description for the continuation
    - **duration**: Additional length in seconds
    """
    try:
        service = get_service()
        result = await service.extend(request)
        return result
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Extend failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chain", response_model=VideoResponse)
async def chain_videos(request: ChainRequest) -> VideoResponse:
    """
    Chain multiple scenes into one video.
    
    - **scenes**: List of {prompt, duration} objects
    - **transition**: fade, wipeleft, radial, dissolve, etc.
    - **transition_duration**: Seconds for transition (0.5-3)
    """
    try:
        if len(request.scenes) < 2:
            raise HTTPException(status_code=400, detail="Need at least 2 scenes")
        if len(request.scenes) > 30:
            raise HTTPException(status_code=400, detail="Maximum 30 scenes")
        
        service = get_service()
        result = await service.chain(request)
        return result
    except Exception as e:
        logger.error(f"Chain failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/blend", response_model=VideoResponse)
async def blend_videos(request: BlendRequest) -> VideoResponse:
    """
    Blend existing videos with transitions.
    
    - **video_ids**: List of video IDs to blend
    - **transition**: Transition type
    - **transition_duration**: Duration in seconds
    """
    try:
        if len(request.video_ids) < 2:
            raise HTTPException(status_code=400, detail="Need at least 2 videos")
        
        service = get_service()
        result = await service.blend(request)
        return result
    except Exception as e:
        logger.error(f"Blend failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# RETRIEVAL ENDPOINTS
# ============================================================================

@router.get("/{video_id}", response_model=VideoResponse)
async def get_video(video_id: str) -> VideoResponse:
    """Get video information by ID."""
    video_path = OUTPUT_DIR / f"{video_id}.mp4"
    thumb_path = OUTPUT_DIR / f"{video_id}_thumb.jpg"
    
    if not video_path.exists():
        raise HTTPException(status_code=404, detail="Video not found")
    
    import cv2
    cap = cv2.VideoCapture(str(video_path))
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = cap.get(cv2.CAP_PROP_FRAME_COUNT)
    cap.release()
    duration = frame_count / fps if fps > 0 else 0
    
    return VideoResponse(
        video_id=video_id,
        status="completed",
        video_url=str(video_path),
        thumbnail_url=str(thumb_path) if thumb_path.exists() else None,
        duration=duration,
        metadata={"file_size": video_path.stat().st_size}
    )


@router.get("/{video_id}/download")
async def download_video(video_id: str):
    """Download video file."""
    video_path = OUTPUT_DIR / f"{video_id}.mp4"
    
    if not video_path.exists():
        raise HTTPException(status_code=404, detail="Video not found")
    
    return FileResponse(
        path=str(video_path),
        media_type="video/mp4",
        filename=f"{video_id}.mp4"
    )


@router.get("/list", response_model=List[VideoResponse])
async def list_videos(
    limit: int = 50,
    offset: int = 0
) -> List[VideoResponse]:
    """List all generated videos."""
    videos = []
    
    video_files = sorted(
        OUTPUT_DIR.glob("*.mp4"),
        key=lambda p: p.stat().st_mtime,
        reverse=True
    )
    
    for path in video_files[offset:offset + limit]:
        video_id = path.stem
        if "_" in video_id:  # Skip thumbnails etc
            continue
        
        thumb_path = OUTPUT_DIR / f"{video_id}_thumb.jpg"
        
        videos.append(VideoResponse(
            video_id=video_id,
            status="completed",
            video_url=str(path),
            thumbnail_url=str(thumb_path) if thumb_path.exists() else None,
            metadata={"file_size": path.stat().st_size}
        ))
    
    return videos


# ============================================================================
# UTILITY ENDPOINTS
# ============================================================================

@router.delete("/{video_id}")
async def delete_video(video_id: str):
    """Delete a video and its thumbnail."""
    video_path = OUTPUT_DIR / f"{video_id}.mp4"
    thumb_path = OUTPUT_DIR / f"{video_id}_thumb.jpg"
    
    if not video_path.exists():
        raise HTTPException(status_code=404, detail="Video not found")
    
    video_path.unlink()
    if thumb_path.exists():
        thumb_path.unlink()
    
    return {"status": "deleted", "video_id": video_id}


@router.get("/models/available")
async def list_models():
    """List available video generation models."""
    return {
        "models": [
            {"id": "grok", "name": "Grok Imagine", "max_duration": 15, "status": "available"},
            {"id": "veo", "name": "Google Veo 3.1", "max_duration": 30, "status": "labs_only"},
            {"id": "sora", "name": "OpenAI Sora 2", "max_duration": 20, "status": "available"},
            {"id": "runway", "name": "Runway Gen-3", "max_duration": 16, "status": "available"},
            {"id": "replicate", "name": "Replicate", "max_duration": 30, "status": "available"}
        ],
        "transitions": [
            "fade", "wipeleft", "wiperight", "wipeup", "wipedown",
            "radial", "dissolve", "circleopen", "circleclose", "none"
        ]
    }
