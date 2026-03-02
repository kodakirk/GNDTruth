"""Database configuration for GNDTruth."""
import os
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

# Get database URL from environment
# For local dev: postgresql+asyncpg://user:password@localhost:5432/gndtruth
# For production: use managed PostgreSQL (Railway, Render, etc.)
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://gndtruth:gndtruth_password@localhost:5432/gndtruth"
)

# Create async engine
engine = create_async_engine(DATABASE_URL, echo=True)

# Create async session factory
async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)


class Base(DeclarativeBase):
    """Base class for all database models."""
    pass


async def create_db_and_tables():
    """Create all database tables."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    """Dependency to get async database session."""
    async with async_session_maker() as session:
        yield session
