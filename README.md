# Echo Companion

An AI companion application with a FastAPI backend and React frontend. Features multi-personality voice interaction, persistent memory, video generation capabilities, and real-time conversation.

## Architecture

```
backend/          # FastAPI Python backend
  app/
    api/          # REST API endpoints
    core/         # Configuration and core logic
    db/           # Database models and migrations
    models/       # Data models
    routes/       # Route handlers
    schemas/      # Pydantic schemas
    services/     # Business logic services
    workers/      # Background task workers

frontend/         # React frontend
  src/
    components/   # UI components
```

## Features

- **Multi-Personality Chat** — Interact with different AI personalities, each with unique traits
- **Voice Interaction** — Text-to-speech and speech-to-text for natural conversation
- **Persistent Memory** — Conversation history and context preserved across sessions
- **Video Generation** — AI-powered video content creation (2026 capabilities)
- **Background Workers** — Async task processing for heavy operations

## Tech Stack

- **Backend**: Python, FastAPI, Pydantic
- **Frontend**: React, TypeScript
- **Database**: SQLite / PostgreSQL
- **Voice**: ElevenLabs TTS, Whisper STT

## Getting Started

```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

## Part of Echo Omega Prime

Echo Companion is a standalone application from the [Echo Omega Prime](https://github.com/bobmcwilliams4/Echo-Omega-Prime) ecosystem.

## Author

**Bobby Don McWilliams II** · bobmcwilliams4@outlook.com

## License

MIT
