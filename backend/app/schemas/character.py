"""
ECHO Companion - Character Schemas
"""
from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.character import CharacterGender, CharacterStyle


class CharacterCreate(BaseModel):
    """Create character request."""
    
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=2000)
    
    gender: CharacterGender
    style: CharacterStyle = CharacterStyle.REALISTIC
    age_appearance: int = Field(default=25, ge=18, le=100)
    
    voice_id: Optional[str] = None
    voice_settings: Optional[dict] = None
    
    personality_traits: Optional[list[str]] = None
    backstory: Optional[str] = Field(None, max_length=5000)
    system_prompt: Optional[str] = Field(None, max_length=10000)
    
    sd_prompt: Optional[str] = Field(None, max_length=2000)
    sd_negative_prompt: Optional[str] = Field(None, max_length=1000)
    
    is_nsfw: bool = False


class CharacterUpdate(BaseModel):
    """Update character request."""
    
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=2000)
    
    gender: Optional[CharacterGender] = None
    style: Optional[CharacterStyle] = None
    age_appearance: Optional[int] = Field(None, ge=18, le=100)
    
    avatar_url: Optional[str] = None
    
    voice_id: Optional[str] = None
    voice_settings: Optional[dict] = None
    
    personality_traits: Optional[list[str]] = None
    backstory: Optional[str] = Field(None, max_length=5000)
    system_prompt: Optional[str] = Field(None, max_length=10000)
    
    sd_prompt: Optional[str] = Field(None, max_length=2000)
    sd_negative_prompt: Optional[str] = Field(None, max_length=1000)
    
    is_public: Optional[bool] = None
    is_nsfw: Optional[bool] = None


class CharacterResponse(BaseModel):
    """Character response model."""
    
    id: UUID
    owner_id: UUID
    
    name: str
    description: Optional[str]
    
    gender: CharacterGender
    style: CharacterStyle
    age_appearance: int
    
    avatar_url: Optional[str]
    reference_images: Optional[list[str]]
    
    voice_id: Optional[str]
    voice_settings: Optional[dict]
    
    personality_traits: Optional[list[str]]
    backstory: Optional[str]
    
    is_public: bool
    is_nsfw: bool
    
    generation_count: int
    
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class CharacterListResponse(BaseModel):
    """Character list response."""
    
    characters: list[CharacterResponse]
    total: int
    page: int
    page_size: int
