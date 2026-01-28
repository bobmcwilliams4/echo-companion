"""
ECHO Companion - Generation Model
Tracks all image/video generation jobs
"""
from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import DateTime, Enum as SQLEnum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class GenerationType(str, Enum):
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"


class GenerationStatus(str, Enum):
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Generation(Base):
    """Generation job record."""
    
    __tablename__ = "generations"
    
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Ownership
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"))
    character_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("characters.id"), nullable=True)
    
    # Job info
    generation_type: Mapped[GenerationType] = mapped_column(SQLEnum(GenerationType))
    status: Mapped[GenerationStatus] = mapped_column(SQLEnum(GenerationStatus), default=GenerationStatus.QUEUED)
    
    # Input
    prompt: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    negative_prompt: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    input_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # For TTS
    params: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    
    # Output
    output_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    thumbnail_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    output_metadata: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    
    # Stats
    duration_seconds: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    file_size_bytes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    
    # Error tracking
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, default=0)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="generations")
    character = relationship("Character", back_populates="generations")
    
    def __repr__(self) -> str:
        return f"<Generation {self.id} ({self.generation_type.value})>"
