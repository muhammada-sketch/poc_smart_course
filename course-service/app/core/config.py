"""
Configuration module for Course Management Service
Aligned with SmartCourse assignment - Course creation, modules, publishing workflows
Shares JWT secret with User Service for authentication
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables
    Uses pydantic-settings for validation and type safety
    """
    # Application
    app_name: str = "SmartCourse Course Management Service"
    debug: bool = False

    # Database - PostgreSQL connection (Phase 2: Separate database for courses)
    database_url: str = "postgresql+asyncpg://postgres:secret@postgres-courses:5432/smartcourse_courses"

    # JWT Configuration - SAME as User Service for token validation
    jwt_secret_key: str = "your-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"

    # Redis Configuration - for write-through caching
    redis_url: str = "redis://redis:6379/0"
    cache_ttl: int = 3600  # 1 hour default TTL

    # Temporal Configuration - for publishing workflow
    temporal_host: str = "temporal:7233"
    temporal_namespace: str = "default"
    temporal_task_queue: str = "course-publishing"

    # Kafka Configuration - for event emission
    kafka_bootstrap_servers: str = "kafka:9092"
    kafka_topic_course_published: str = "course.published"

    # CORS
    cors_origins: list = ["*"]

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """
    Cached settings instance - ensures single configuration load
    """
    return Settings()
