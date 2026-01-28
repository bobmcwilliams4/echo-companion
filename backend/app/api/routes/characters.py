"""
ECHO Companion - Character API Routes
"""
from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from loguru import logger
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user, get_verified_user
from app.models.user import User
from app.models.character import Character
from app.schemas.character import (
    CharacterCreate,
    CharacterUpdate,
    CharacterResponse,
    CharacterListResponse,
)


router = APIRouter(prefix="/characters", tags=["characters"])


@router.post("/", response_model=CharacterResponse, status_code=status.HTTP_201_CREATED)
async def create_character(
    data: CharacterCreate,
    current_user: User = Depends(get_verified_user),
    db: AsyncSession = Depends(get_db),
) -> CharacterResponse:
    """Create a new character."""
    character = Character(
        owner_id=current_user.id,
        **data.model_dump(),
    )
    
    db.add(character)
    await db.flush()
    await db.refresh(character)
    
    logger.info(f"Character created: {character.name} by user {current_user.id}")
    
    return CharacterResponse.model_validate(character)


@router.get("/", response_model=CharacterListResponse)
async def list_characters(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    include_public: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CharacterListResponse:
    """List user's characters."""
    # Build query
    query = select(Character)
    
    if include_public:
        query = query.where(
            (Character.owner_id == current_user.id) | 
            (Character.is_public == True)
        )
    else:
        query = query.where(Character.owner_id == current_user.id)
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar_one()
    
    # Paginate
    query = query.offset((page - 1) * page_size).limit(page_size)
    query = query.order_by(Character.created_at.desc())
    
    result = await db.execute(query)
    characters = result.scalars().all()
    
    return CharacterListResponse(
        characters=[CharacterResponse.model_validate(c) for c in characters],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{character_id}", response_model=CharacterResponse)
async def get_character(
    character_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CharacterResponse:
    """Get a specific character."""
    result = await db.execute(
        select(Character).where(Character.id == character_id)
    )
    character = result.scalar_one_or_none()
    
    if not character:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Character not found",
        )
    
    # Check access
    if character.owner_id != current_user.id and not character.is_public:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this character",
        )
    
    return CharacterResponse.model_validate(character)


@router.patch("/{character_id}", response_model=CharacterResponse)
async def update_character(
    character_id: UUID,
    data: CharacterUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CharacterResponse:
    """Update a character."""
    result = await db.execute(
        select(Character).where(Character.id == character_id)
    )
    character = result.scalar_one_or_none()
    
    if not character:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Character not found",
        )
    
    if character.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to modify this character",
        )
    
    # Update fields
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(character, field, value)
    
    character.updated_at = datetime.utcnow()
    await db.flush()
    await db.refresh(character)
    
    return CharacterResponse.model_validate(character)


@router.delete("/{character_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_character(
    character_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a character."""
    result = await db.execute(
        select(Character).where(Character.id == character_id)
    )
    character = result.scalar_one_or_none()
    
    if not character:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Character not found",
        )
    
    if character.owner_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this character",
        )
    
    await db.delete(character)
    await db.flush()
    
    logger.info(f"Character deleted: {character.name} by user {current_user.id}")
