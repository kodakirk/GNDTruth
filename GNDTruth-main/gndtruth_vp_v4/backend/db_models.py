"""Database models for GNDTruth (SQLAlchemy ORM)."""
from datetime import datetime
from typing import Optional
from sqlalchemy import String, Integer, Float, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from fastapi_users.db import SQLAlchemyBaseUserTable
import enum

from .database import Base


class SubscriptionTier(str, enum.Enum):
    """User subscription tiers."""
    FREE = "free"
    PRO = "pro"
    ENTERPRISE = "enterprise"


class User(SQLAlchemyBaseUserTable[int], Base):
    """User model with authentication and subscription info."""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(length=320), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(length=1024), nullable=False)
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)
    is_superuser: Mapped[bool] = mapped_column(default=False, nullable=False)
    is_verified: Mapped[bool] = mapped_column(default=False, nullable=False)

    # Additional user fields
    full_name: Mapped[Optional[str]] = mapped_column(String(length=255), nullable=True)
    subscription_tier: Mapped[SubscriptionTier] = mapped_column(
        SQLEnum(SubscriptionTier),
        default=SubscriptionTier.FREE,
        nullable=False
    )
    stripe_customer_id: Mapped[Optional[str]] = mapped_column(String(length=255), nullable=True)
    stripe_subscription_id: Mapped[Optional[str]] = mapped_column(String(length=255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )

    # Usage tracking (for current month)
    current_month_analyses: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_reset_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    analyses: Mapped[list["Analysis"]] = relationship("Analysis", back_populates="user", cascade="all, delete-orphan")


class Analysis(Base):
    """Record of paper analysis performed by user."""
    __tablename__ = "analyses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    paper_id: Mapped[str] = mapped_column(String(length=255), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    # Optional human-readable title stored at analysis time
    paper_title: Mapped[Optional[str]] = mapped_column(String(length=512), nullable=True)

    # Analysis results
    citations_analyzed: Mapped[int] = mapped_column(Integer, nullable=False)
    support_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    extend_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    neutral_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    refute_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    consensus_score: Mapped[float] = mapped_column(Float, nullable=False)

    # Processing metadata
    processing_time_seconds: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(String(length=1000), nullable=True)

    # Relationship
    user: Mapped["User"] = relationship("User", back_populates="analyses")


class APIKey(Base):
    """API keys for programmatic access (Pro/Enterprise users)."""
    __tablename__ = "api_keys"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    key_hash: Mapped[str] = mapped_column(String(length=255), unique=True, index=True, nullable=False)
    key_prefix: Mapped[str] = mapped_column(String(length=10), nullable=False)  # First 8 chars for display
    name: Mapped[str] = mapped_column(String(length=100), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    last_used_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)

    # Usage tracking
    total_requests: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
