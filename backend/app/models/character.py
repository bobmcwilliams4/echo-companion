"""
ECHO Companion - Character Model
"""
from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import Boolean, DateTime, Enum as SQLEnum, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class CharacterGender(str, Enum):
    FEMALE = "female"
    MALE = "male"
    NONBINARY = "nonbinary"


class CharacterStyle(str, Enum):
    REALISTIC = "realistic"
    ANIME = "anime"
    SEMI_REALISTIC = "semi_realistic"
    ARTISTIC = "artistic"


class Character(Base):
    """AI companion character model."""
    
    __tablename__ = "characters"
    
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Ownership
    owner_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"))
    
    # Basic info
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Appearance
    gender: Mapped[CharacterGender] = mapped_column(SQLEnum(CharacterGender))
    style: Mapped[CharacterStyle] = mapped_column(SQLEnum(CharacterStyle), default=CharacterStyle.REALISTIC)
    age_appearance: Mapped[int] = mapped_column(Integer, default=25)
    
    # Images
    avatar_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reference_images: Mapped[Optional[list]] = mapped_column(JSONB, nullable=True, default=list)
    
    # Voice
    voice_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    voice_settings: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    
    # Personality
    personality_traits: Mapped[Optional[list]] = mapped_column(JSONB, nullable=True, default=list)
    backstory: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    system_prompt: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Generation settings
    sd_prompt: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    sd_negative_prompt: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    lora_weights: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    
    # Status
    is_public: Mapped[bool] = mapped_column(Boolean, default=False)
    is_nsfw: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Stats
    generation_count: Mapped[int] = mapped_column(Integer, default=0)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    owner = relationship("User", back_populates="characters")
    generations = relationship("Generation", back_populates="character", lazy="dynamic")
    
    def __repr__(self) -> str:
        return f"<Character {self.name}>"
