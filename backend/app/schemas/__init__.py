"""ECHO Companion - Pydantic Schemas."""
from app.schemas.auth import (
    Token,
    TokenPayload,
    UserCreate,
    UserLogin,
    UserResponse,
    UserUpdate,
    PasswordChange,
    PasswordReset,
    PasswordResetConfirm,
    AgeVerification,
)
from app.schemas.character import (
    CharacterCreate,
    CharacterUpdate,
    CharacterResponse,
    CharacterListResponse,
)
from app.schemas.generation import (
    ImageGenerationRequest,
    ImageGenerationResponse,
    ImageGenerationResult,
    VideoGenerationRequest,
    VideoGenerationResponse,
    VideoGenerationResult,
    JobStatus,
    JobType,
    JobStatusResponse,
    JobListResponse,
)

__all__ = [
    # Auth
    "Token",
    "TokenPayload",
    "UserCreate",
    "UserLogin",
    "UserResponse",
    "UserUpdate",
    "PasswordChange",
    "PasswordReset",
    "PasswordResetConfirm",
    "AgeVerification",
    # Character
    "CharacterCreate",
    "CharacterUpdate",
    "CharacterResponse",
    "CharacterListResponse",
    # Generation
    "ImageGenerationRequest",
    "ImageGenerationResponse",
    "ImageGenerationResult",
    "VideoGenerationRequest",
    "VideoGenerationResponse",
    "VideoGenerationResult",
    "JobStatus",
    "JobType",
    "JobStatusResponse",
    "JobListResponse",
]
