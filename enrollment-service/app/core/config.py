"""
Configuration module for Enrollment Service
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
    app_name: str = "SmartCourse Enrollment Service"
    debug: bool = False

    # Database - PostgreSQL connection (Phase 2: Separate database for enrollments)
    database_url: str = "postgresql+asyncpg://postgres:secret@postgres-enrollment:5432/smartcourse_enrollment"

    # JWT Configuration - SAME as User Service for token validation
    jwt_secret_key: str = "your-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"

    # Temporal Configuration - for enrollment workflow
    temporal_host: str = "temporal:7233"
    temporal_namespace: str = "default"
    temporal_task_queue: str = "enrollment-processing"

    # Kafka Configuration - for event emission
    kafka_bootstrap_servers: str = "kafka:9092"
    kafka_topic_enrollment_created: str = "enrollment.created"
    kafka_topic_progress_updated: str = "progress.updated"

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """
    Cached settings instance - ensures single configuration load
    """
    return Settings()
