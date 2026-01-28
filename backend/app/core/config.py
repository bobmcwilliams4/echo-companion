"""
ECHO Companion - Configuration Settings
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic import field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""
    
    # App info
    APP_NAME: str = "ECHO Companion"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Security
    SECRET_KEY: str = "change-me-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    ALGORITHM: str = "HS256"
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://user:pass@localhost:5432/echo_companion"
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Paths
    BASE_DIR: Path = Path("P:/SOVEREIGN_APPS/EchoCompanion")
    AI_DIR: Path = Path("E:/AI")
    MUSETALK_DIR: Path = Path("E:/AI/MuseTalk")
    COMFYUI_DIR: Path = Path("E:/AI/ComfyUI")
    
    # Storage
    UPLOAD_DIR: Path = Path("P:/SOVEREIGN_APPS/EchoCompanion/uploads")
    OUTPUT_DIR: Path = Path("P:/SOVEREIGN_APPS/EchoCompanion/outputs")
    TEMP_DIR: Path = Path("P:/SOVEREIGN_APPS/EchoCompanion/temp")
    VIDEO_OUTPUT_DIR: Path = Path("P:/SOVEREIGN_APPS/EchoCompanion/outputs/videos")
    IMAGE_OUTPUT_DIR: Path = Path("P:/SOVEREIGN_APPS/EchoCompanion/outputs/images")
    AUDIO_OUTPUT_DIR: Path = Path("P:/SOVEREIGN_APPS/EchoCompanion/outputs/audio")
    
    # Cloudflare R2
    R2_ACCOUNT_ID: Optional[str] = None
    R2_ACCESS_KEY_ID: Optional[str] = None
    R2_SECRET_ACCESS_KEY: Optional[str] = None
    R2_BUCKET_NAME: str = "echo-companion"
    R2_PUBLIC_URL: Optional[str] = None
    
    # ElevenLabs
    ELEVENLABS_API_KEY: Optional[str] = None
    ELEVENLABS_DEFAULT_VOICE: str = "echo_prime"
    
    # ComfyUI
    COMFYUI_API_URL: str = "http://localhost:8188"
    
    # Age Verification
    AGE_VERIFICATION_REQUIRED: bool = True
    MIN_AGE: int = 18
    
    # Generation limits (per day)
    FREE_IMAGE_LIMIT: int = 5
    FREE_VIDEO_LIMIT: int = 2
    PREMIUM_IMAGE_LIMIT: int = 100
    PREMIUM_VIDEO_LIMIT: int = 50
    VIP_IMAGE_LIMIT: int = -1  # Unlimited
    VIP_VIDEO_LIMIT: int = -1  # Unlimited
    
    # CORS
    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "https://echo-companion.echo-op.com",
    ]
    
    @field_validator("BASE_DIR", "AI_DIR", "MUSETALK_DIR", "COMFYUI_DIR", 
                     "UPLOAD_DIR", "OUTPUT_DIR", "TEMP_DIR", "VIDEO_OUTPUT_DIR",
                     "IMAGE_OUTPUT_DIR", "AUDIO_OUTPUT_DIR", mode="before")
    @classmethod
    def ensure_path(cls, v):
        return Path(v) if isinstance(v, str) else v
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
