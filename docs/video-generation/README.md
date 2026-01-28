# AI Video Generation - EchoCompanion Integration

## Quick Start

This module provides AI video generation capabilities for EchoCompanion.

### Full Documentation
See: `I:\DOCUMENTATION_SYSTEM\AI_VIDEO_GENERATION\AI_VIDEO_GENERATION_EXPANDED_GUIDE.md`

### Core Features
- Text-to-Video generation (Grok, Veo, Sora)
- Video chaining for long-form content (30+ clips)
- Seamless morphing and blending
- ElevenLabs voice integration
- Production pipeline with swarm workers

### Quick Integration

```python
from video_gen import VideoProductionPipeline, VideoJob, VideoProject

# Initialize pipeline
pipeline = VideoProductionPipeline(
    redis_url="redis://localhost:6379",
    max_workers=5
)

# Simple generation
job = VideoJob(
    job_id="my_video_001",
    prompt="Drone shot over futuristic city at sunset",
    duration=10,
    api_provider="grok"
)
pipeline.submit_job(job)

# Multi-scene project
project = VideoProject(
    project_id="my_project",
    name="Demo Video",
    scenes=[job1, job2, job3],
    style_guide={"aesthetic": "cinematic"},
    output_settings={"resolution": "1920x1080"}
)
pipeline.submit_project(project)
```

### API Endpoints (When Running)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/video/generate` | POST | Submit generation job |
| `/api/video/status/{job_id}` | GET | Check job status |
| `/api/video/project` | POST | Submit multi-scene project |
| `/api/video/project/{id}` | GET | Get project status |

### Environment Variables

```env
GROK_API_KEY=your_grok_key
VEO_API_KEY=your_veo_key
ELEVENLABS_API_KEY=your_elevenlabs_key
R2_ACCESS_KEY=your_r2_key
R2_SECRET_KEY=your_r2_secret
REDIS_URL=redis://localhost:6379
```
