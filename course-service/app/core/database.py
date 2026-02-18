"""
Database configuration for Course Management Service
Aligned with SmartCourse assignment - PostgreSQL with async SQLAlchemy
Shares same database as User Service
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from app.core.config import get_settings

settings = get_settings()

# Create async engine for PostgreSQL
engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,
    future=True,
)

# Async session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# Base class for declarative models
Base = declarative_base()


async def get_db():
    """
    Dependency for FastAPI routes to get database session
    Yields an async session and ensures proper cleanup
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    """
    Initialize database - create all tables
    Note: In production, use Alembic for migrations
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
