# EchoCompanion Video Generation System
## Integration with AI Video Generation Documentation

---

## Documentation Reference

All AI Video Generation documentation is centralized at:

```
I:\DOCUMENTATION_SYSTEM\AI_VIDEO_GENERATION\
├── INDEX.md                           # Navigation index
├── AI_VIDEO_GENERATION_MASTER_GUIDE.md # Complete 1500+ line reference
├── QUICK_REFERENCE.md                  # Cheat sheet
└── AI_OPERATIONS_MANUAL.md             # For AI agents
```

---

## Service Files

| File | Purpose |
|------|---------|
| `video_generator.py` | MuseTalk lip-sync video generation |
| `ai_video_generator.py` | Full AI video pipeline (1500+ lines) |
| `tts_service.py` | ElevenLabs TTS integration |

---

## Quick Start

```python
from app.services.ai_video_generator import AIVideoGenerator

# Initialize
generator = AIVideoGenerator()

# Single clip
video = await generator.generate_clip(
    prompt="Futuristic city at night, neon lights",
    duration=10
)

# Chained video
video = await generator.generate_chained(
    prompts=["Scene 1...", "Scene 2...", "Scene 3..."],
    transitions="fade"
)

# With narration
video = await generator.generate_with_narration(
    prompts=["Scene 1...", "Scene 2..."],
    script="Welcome to the future...",
    voice="echo_prime"
)
```

---

## Output Directories

```
P:\SOVEREIGN_APPS\EchoCompanion\
├── outputs/
│   ├── audio/      # TTS audio files
│   ├── images/     # Generated images
│   └── videos/     # Final video outputs
├── temp/           # Working files (auto-cleanup)
└── uploads/        # User uploads
```

---

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/video/generate` | POST | Generate single video |
| `/api/video/chain` | POST | Generate chained video |
| `/api/video/status/{id}` | GET | Check generation status |
| `/api/video/download/{id}` | GET | Download completed video |

---

## Configuration

Settings in `app/core/config.py`:

```python
# Video Generation
VIDEO_OUTPUT_DIR = Path("outputs/videos")
TEMP_DIR = Path("temp")
MUSETALK_DIR = Path("...")  # For lip-sync

# API Keys (from vault)
GROK_API_KEY = "vault:GROK_API_KEY"
ELEVENLABS_API_KEY = "vault:ELEVENLABS_API_KEY"
REPLICATE_API_TOKEN = "vault:REPLICATE_API_TOKEN"

# GPU
CUDA_VISIBLE_DEVICES = "0,1"
```

---

## Dependencies

```
opencv-python>=4.8.0
mediapipe>=0.10.0
numpy>=1.24.0
httpx>=0.24.0
ffmpeg-python>=0.2.0
loguru>=0.7.0
```

---

*See I:\DOCUMENTATION_SYSTEM\AI_VIDEO_GENERATION\ for complete documentation*
