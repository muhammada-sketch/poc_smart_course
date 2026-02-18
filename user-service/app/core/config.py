"""
Configuration module for User Service
Aligned with SmartCourse assignment - Week 1: Service Foundations
Loads settings from environment variables for JWT, database, etc.
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables
    Uses pydantic-settings for validation and type safety
    """
    # Application
    app_name: str = "SmartCourse User Service"
    debug: bool = False

    # Database - PostgreSQL connection (Phase 2: Separate database for users)
    database_url: str = "postgresql+asyncpg://postgres:secret@postgres-users:5432/smartcourse_users"

    # JWT Configuration - HS256 simplified auth as per assignment
    jwt_secret_key: str = "your-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 30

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
