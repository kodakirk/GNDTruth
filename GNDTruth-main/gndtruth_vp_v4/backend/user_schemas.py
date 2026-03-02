"""Pydantic schemas for user authentication and management."""
from typing import Optional
from fastapi_users import schemas
from pydantic import BaseModel, EmailStr
from datetime import datetime

from .db_models import SubscriptionTier


class UserRead(schemas.BaseUser[int]):
    """Schema for reading user data."""
    id: int
    email: EmailStr
    is_active: bool = True
    is_superuser: bool = False
    is_verified: bool = False
    full_name: Optional[str] = None
    subscription_tier: SubscriptionTier
    created_at: datetime
    current_month_analyses: int
    last_reset_date: datetime


class UserCreate(schemas.BaseUserCreate):
    """Schema for user registration."""
    email: EmailStr
    password: str
    full_name: Optional[str] = None


class UserUpdate(schemas.BaseUserUpdate):
    """Schema for updating user data."""
    password: Optional[str] = None
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None


class UsageStats(BaseModel):
    """User usage statistics."""
    current_month_analyses: int
    limit: int
    remaining: int
    subscription_tier: SubscriptionTier
    reset_date: datetime


class AnalysisHistory(BaseModel):
    """Analysis history item."""
    id: int
    paper_id: str
    paper_title: Optional[str] = None
    created_at: datetime
    citations_analyzed: int
    support_count: int
    extend_count: int
    neutral_count: int
    refute_count: int
    consensus_score: float
    processing_time_seconds: Optional[float]
