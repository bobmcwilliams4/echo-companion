"""
Video Generation API Routes for EchoCompanion
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from typing import Optional
from loguru import logger

router = APIRouter(prefix="/api/video", tags=["video"])

# Global pipeline instance (lazy loaded)
_pipeline = None


def get_pipeline():
    """Get or create pipeline instance"""
    global _pipeline
    if _pipeline is None:
        from ..services.video_gen import VideoProductionPipeline
        _pipeline = VideoProductionPipeline(max_workers=3)
    return _pipeline


# ========================
# REQUEST MODELS
# ========================

class GenerateRequest(BaseModel):
    """Single video generation request"""
    prompt: str = Field(..., description="Text prompt for video generation")
    duration: int = Field(10, ge=2, le=30, description="Duration in seconds")
    style: str = Field("cinematic", description="Style preset")
    api_provider: str = Field("grok", description="API provider: grok, veo, replicate")
    priority: int = Field(5, ge=1, le=10, description="Job priority")


class SceneRequest(BaseModel):
    """Scene within a project"""
    prompt: str
    duration: int = 10
    api_provider: str = "grok"


class ProjectRequest(BaseModel):
    """Multi-scene project request"""
    name: str = Field(..., description="Project name")
    scenes: list[SceneRequest] = Field(..., min_length=1)
    style_guide: dict = Field(default_factory=dict)
    output_settings: dict = Field(default_factory=dict)


class NarrationRequest(BaseModel):
    """Voice narration request"""
    text: str = Field(..., description="Text to speak")
    voice: str = Field("echo_prime", description="Voice name")
    emotion: str = Field("neutral", description="Emotional tone")


# ========================
# ROUTES
# ========================

@router.post("/generate")
async def generate_video(request: GenerateRequest, background_tasks: BackgroundTasks):
    """
    Submit a video generation job.
    Returns job_id for status tracking.
    """
    from ..services.video_gen import VideoJob
    
    pipeline = get_pipeline()
    
    job = VideoJob(
        prompt=request.prompt,
        duration=request.duration,
        style=request.style,
        api_provider=request.api_provider,
        priority=request.priority
    )
    
    job_id = pipeline.submit_job(job)
    
    # Start processing in background
    async def process_job():
        result = await pipeline.process_single_job(job)
        logger.info(f"Background job completed: {result}")
    
    background_tasks.add_task(process_job)
    
    return {
        "status": "submitted",
        "job_id": job_id,
        "message": f"Video generation started for: {request.prompt[:50]}..."
    }


@router.get("/status/{job_id}")
async def get_job_status(job_id: str):
    """Get status of a video generation job"""
    pipeline = get_pipeline()
    status = pipeline.get_job_status(job_id)
    
    if not status:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    
    return status


@router.post("/project")
async def create_project(request: ProjectRequest, background_tasks: BackgroundTasks):
    """Submit a multi-scene video project"""
    from ..services.video_gen import VideoJob, VideoProject
    
    pipeline = get_pipeline()
    
    scenes = [
        VideoJob(
            prompt=scene.prompt,
            duration=scene.duration,
            api_provider=scene.api_provider
        )
        for scene in request.scenes
    ]
    
    project = VideoProject(
        name=request.name,
        scenes=scenes,
        style_guide=request.style_guide,
        output_settings=request.output_settings
    )
    
    project_id = pipeline.submit_project(project)
    
    return {
        "status": "submitted",
        "project_id": project_id,
        "scene_count": len(scenes),
        "message": f"Project '{request.name}' submitted with {len(scenes)} scenes"
    }


@router.get("/project/{project_id}")
async def get_project_status(project_id: str):
    """Get status of a video project"""
    pipeline = get_pipeline()
    
    if pipeline.redis:
        data = pipeline.redis.hgetall(f"video_project:{project_id}")
        if not data:
            raise HTTPException(status_code=404, detail=f"Project {project_id} not found")
        return {k.decode(): v.decode() for k, v in data.items()}
    else:
        if project_id in pipeline._projects:
            project = pipeline._projects[project_id]
            return {
                "project_id": project.project_id,
                "name": project.name,
                "status": project.status,
                "final_video": project.final_video,
                "scene_count": len(project.scenes)
            }
        raise HTTPException(status_code=404, detail=f"Project {project_id} not found")


@router.post("/narration")
async def generate_narration(request: NarrationRequest):
    """Generate voice narration using ElevenLabs"""
    pipeline = get_pipeline()
    
    try:
        audio = pipeline.voice_system.generate_speech(
            text=request.text,
            voice_name=request.voice,
            emotion=request.emotion
        )
        
        filename = f"narration_{request.voice}.mp3"
        path = pipeline.voice_system.save_audio(audio, filename)
        
        return {
            "status": "completed",
            "audio_path": path,
            "voice": request.voice,
            "emotion": request.emotion
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats")
async def get_pipeline_stats():
    """Get pipeline statistics"""
    pipeline = get_pipeline()
    return pipeline.get_stats()


@router.get("/voices")
async def list_voices():
    """List available voices for narration"""
    pipeline = get_pipeline()
    
    return {
        "voices": list(pipeline.voice_system.VOICES.keys()),
        "emotions": list(pipeline.voice_system.EMOTIONS.keys()),
        "details": {
            name: {"description": config["description"]}
            for name, config in pipeline.voice_system.VOICES.items()
        }
    }


@router.get("/providers")
async def list_providers():
    """List available video generation providers"""
    return {
        "providers": [
            {
                "name": "grok",
                "description": "Grok Imagine - Fast, API-friendly",
                "max_duration": 15,
                "cost": "$0.10/clip"
            },
            {
                "name": "veo",
                "description": "Google Veo 3.1 - High quality, native audio",
                "max_duration": 30,
                "cost": "varies"
            },
            {
                "name": "replicate",
                "description": "Replicate models - Multiple options",
                "max_duration": 10,
                "cost": "varies by model"
            }
        ]
    }
