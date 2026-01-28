"""ECHO Companion - API Routes."""
from fastapi import APIRouter

from app.api.routes import auth, generation, characters, ai_video, wellness


api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(generation.router)
api_router.include_router(characters.router)
api_router.include_router(ai_video.router)
api_router.include_router(wellness.router)
