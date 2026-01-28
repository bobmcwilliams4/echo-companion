"""
ECHO Companion - User Model
"""
from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import Boolean, DateTime, Enum as SQLEnum, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class SubscriptionTier(str, Enum):
    """User subscription tiers."""
    FREE = "free"
    PREMIUM = "premium"
    VIP = "vip"


class User(Base):
    """User account model."""
    
    __tablename__ = "users"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    
    # Auth
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    
    # Profile
    username: Mapped[Optional[str]] = mapped_column(String(50), unique=True, nullable=True)
    display_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    avatar_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Age verification
    age_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    age_verified_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    date_of_birth: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    # Subscription
    subscription_tier: Mapped[SubscriptionTier] = mapped_column(
        SQLEnum(SubscriptionTier),
        default=SubscriptionTier.FREE,
    )
    subscription_expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )
    last_login_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    # Relationships
    characters = relationship("Character", back_populates="owner", lazy="dynamic")
    generations = relationship("Generation", back_populates="user", lazy="dynamic")
    
    def __repr__(self) -> str:
        return f"<User {self.email}>"
    
    @property
    def is_premium(self) -> bool:
        """Check if user has premium or higher subscription."""
        if self.subscription_expires_at and self.subscription_expires_at < datetime.utcnow():
            return False
        return self.subscription_tier in (SubscriptionTier.PREMIUM, SubscriptionTier.VIP)
    
    @property
    def is_vip(self) -> bool:
        """Check if user has VIP subscription."""
        if self.subscription_expires_at and self.subscription_expires_at < datetime.utcnow():
            return False
        return self.subscription_tier == SubscriptionTier.VIP
