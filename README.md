<p align="center">
  <h1 align="center">Echo Companion</h1>
  <p align="center">
    AI-powered companion platform with multi-personality chat, video generation, wellness coaching, and emotion detection.
  </p>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.11+-blue?logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/FastAPI-0.109+-009688?logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/React-18.3-61DAFB?logo=react&logoColor=white" alt="React 18">
  <img src="https://img.shields.io/badge/SQLAlchemy-async-red?logo=python&logoColor=white" alt="SQLAlchemy">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="License">
  <img src="https://img.shields.io/badge/lines-9%2C300+-purple" alt="9,300+ lines">
</p>

---

## Overview

Echo Companion is a full-stack AI companion application built on FastAPI and React. It provides conversational AI with multiple personality modes, real-time emotion detection, AI-powered image and video generation, and a therapeutic wellness module implementing CBT/DBT techniques. The platform connects to the Echo Prime AI cloud service for multi-model inference and ElevenLabs for voice synthesis.

---

## Architecture

```
echo-companion/
+-- backend/
|   +-- app/
|   |   +-- api/                  # API route handlers
|   |   |   +-- routes/
|   |   |   |   +-- auth.py       # Authentication (JWT)
|   |   |   |   +-- characters.py # Character CRUD
|   |   |   |   +-- generation.py # Image/video generation
|   |   |   |   +-- ai_video.py   # AI video pipeline
|   |   |   |   +-- wellness.py   # Wellness/therapy endpoints
|   |   |   +-- deps.py           # Dependency injection
|   |   |   +-- video_router.py   # Video generation routes
|   |   +-- core/
|   |   |   +-- config.py         # Pydantic settings (env-driven)
|   |   |   +-- security.py       # JWT token management
|   |   +-- db/
|   |   |   +-- base.py           # SQLAlchemy models base
|   |   |   +-- session.py        # Async database session
|   |   +-- models/
|   |   |   +-- user.py           # User ORM model
|   |   |   +-- character.py      # Character ORM model
|   |   |   +-- generation.py     # Generation job model
|   |   +-- schemas/
|   |   |   +-- auth.py           # Auth request/response schemas
|   |   |   +-- character.py      # Character schemas
|   |   |   +-- generation.py     # Generation schemas
|   |   |   +-- ai_video.py       # Video generation schemas
|   |   +-- services/
|   |   |   +-- echo_prime.py     # Echo Prime AI cloud client
|   |   |   +-- tts_service.py    # ElevenLabs TTS integration
|   |   |   +-- image_generator.py# ComfyUI image generation
|   |   |   +-- video_generator.py# Video generation pipeline
|   |   |   +-- ai_video_generator.py
|   |   |   +-- wellness_service.py # CBT/DBT therapeutic engine
|   |   |   +-- video_gen/        # Advanced video pipeline
|   |   |       +-- pipeline.py   # Multi-stage render pipeline
|   |   |       +-- generators.py # Frame generators
|   |   |       +-- processing.py # Post-processing
|   |   |       +-- audio.py      # Audio synthesis
|   |   |       +-- jobs.py       # Background job queue
|   |   +-- workers/
|   |   |   +-- generation_worker.py # Async generation worker
|   |   +-- main.py               # FastAPI app factory
|   +-- requirements.txt
+-- frontend/
|   +-- src/
|       +-- components/
|           +-- wellness/
|               +-- WellnessChat.tsx    # Therapeutic chat UI
|               +-- WellnessDashboard.tsx # Wellness analytics
+-- docs/
+-- outputs/                       # Generated media output
+-- uploads/                       # User uploads
```

---

## Features

### AI Companion Chat
| Feature | Description |
|---------|-------------|
| Multi-Personality | Bree (warm companion), Echo (analytical), Sage (creative), custom characters |
| Emotion Detection | Real-time valence/arousal analysis on user messages |
| Character Backstory | AI-generated character backgrounds and lore |
| Roleplay Mode | Interactive scenario-based conversation |
| Conversation Memory | Persistent chat history per user and character |
| Voice Output | ElevenLabs TTS with emotion-matched voice delivery |

### Image and Video Generation
| Feature | Description |
|---------|-------------|
| ComfyUI Integration | Local Stable Diffusion via ComfyUI API (port 8188) |
| AI Video Pipeline | Multi-stage video generation (prompt to rendered output) |
| MuseTalk | Lip-sync talking head generation |
| Background Workers | Async job queue for long-running generation tasks |
| Generation Limits | Tiered rate limiting (Free: 5 images/2 videos per day, Premium: 100/50, VIP: unlimited) |
| Cloud Storage | Cloudflare R2 bucket for generated media |

### ECHO Wellness Module
| Feature | Description |
|---------|-------------|
| Cognitive Distortion Detection | 10 Beck's CBT patterns detected via keyword analysis |
| DBT Skills Library | 4 categories: Mindfulness, Distress Tolerance, Emotion Regulation, Interpersonal Effectiveness |
| Session Tracking | Start/end sessions, log emotional states over time |
| User Wellness Profiles | Track common distortions, triggers, emotional baselines, streaks |
| Cognitive Reframing | Automated reframe suggestions for detected distortion patterns |
| Coping Techniques | Intensity-matched suggestions (TIPP for crisis, grounding for low intensity) |
| Breathing Exercises | Box Breathing, 4-7-8, Calming Breath with guided timing |
| Affirmations | Categorized affirmations (general, anxiety, depression, self-esteem) |
| Journal Prompts | Reflection, gratitude, growth, and future visualization prompts |
| Crystal Memory Persistence | Session data and profiles saved to local crystal storage |

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| **Backend** | Python 3.11+, FastAPI, Pydantic v2, SQLAlchemy (async), Loguru |
| **Frontend** | React 18, Next.js, TypeScript, Tailwind CSS |
| **Database** | PostgreSQL (async via asyncpg) |
| **Cache** | Redis |
| **AI Services** | Echo Prime Cloud (Groq/Claude), ElevenLabs v3 TTS |
| **Image Gen** | ComfyUI (Stable Diffusion), MuseTalk |
| **Video Gen** | Custom pipeline with FFmpeg, audio synthesis |
| **Storage** | Cloudflare R2 |
| **Auth** | JWT (HS256), 7-day access tokens |

---

## API Reference

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Create new user account |
| POST | `/api/v1/auth/login` | Login, returns JWT |
| GET | `/api/v1/auth/me` | Get current user profile |

### Characters
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/characters` | List all characters |
| POST | `/api/v1/characters` | Create new character |
| GET | `/api/v1/characters/{id}` | Get character details |
| PUT | `/api/v1/characters/{id}` | Update character |
| DELETE | `/api/v1/characters/{id}` | Delete character |

### Generation
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/generate/image` | Generate AI image |
| POST | `/api/v1/generate/video` | Generate AI video |
| GET | `/api/v1/generate/status/{job_id}` | Check generation job status |

### AI Video
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/video/create` | Create video from prompt |
| GET | `/api/v1/video/jobs` | List video generation jobs |

### Wellness
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/wellness/session/start` | Start wellness session |
| POST | `/api/v1/wellness/session/{id}/end` | End session with summary |
| POST | `/api/v1/wellness/analyze` | Analyze text for cognitive distortions |
| POST | `/api/v1/wellness/emotion/log` | Log emotional state |
| GET | `/api/v1/wellness/dbt/{category}` | Get DBT skill info |
| GET | `/api/v1/wellness/coping` | Get coping technique suggestion |
| GET | `/api/v1/wellness/breathing/{type}` | Get breathing exercise |
| GET | `/api/v1/wellness/affirmation` | Get affirmation |
| GET | `/api/v1/wellness/journal` | Get journal prompt |
| GET | `/api/v1/wellness/insights/{user_id}` | Get user wellness insights |

### System
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/docs` | Swagger UI (debug mode only) |

---

## Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL
- Redis
- Node.js 18+ (frontend)

### Backend
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
# Edit .env with database URL, API keys, etc.
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql+asyncpg://...` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `SECRET_KEY` | JWT signing key | (change in production) |
| `ELEVENLABS_API_KEY` | ElevenLabs TTS API key | - |
| `R2_ACCOUNT_ID` | Cloudflare R2 account | - |
| `R2_ACCESS_KEY_ID` | R2 access key | - |
| `R2_SECRET_ACCESS_KEY` | R2 secret key | - |
| `COMFYUI_API_URL` | ComfyUI server URL | `http://localhost:8188` |
| `DEBUG` | Enable debug mode | `false` |

---

## Cognitive Distortion Detection

The wellness module detects 10 cognitive distortion patterns from Beck's CBT model:

| Pattern | Example Keyword Triggers |
|---------|-------------------------|
| All-or-Nothing Thinking | "always", "never", "completely", "perfect" |
| Overgeneralization | "everyone", "no one", "nothing", "everything" |
| Mental Filter | "but", "doesn't matter", "ruined by" |
| Disqualifying the Positive | "doesn't count", "lucky", "fluke" |
| Jumping to Conclusions | "probably", "must think", "will definitely" |
| Magnification | "catastrophe", "disaster", "horrible" |
| Emotional Reasoning | "I feel", "feels like", "seems like I am" |
| Should Statements | "should", "must", "ought", "have to" |
| Labeling | "I'm a loser", "they're a failure" |
| Personalization | "my fault", "because of me", "I caused" |

---

## License

MIT License. See LICENSE file for details.

## Part of Echo Omega Prime

Built by [Echo Prime Technologies](https://echo-ept.com) as part of the Echo Omega Prime autonomous AI platform.
