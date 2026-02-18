"""
Configuration for Analytics Service
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Analytics Service Settings"""

    # Database (Phase 2: Separate database for analytics)
    database_url: str = "postgresql+asyncpg://postgres:secret@postgres-analytics:5432/smartcourse_analytics"

    # Kafka-based messaging)
    kafka_bootstrap_servers: str = "kafka:9092"
    kafka_group_id: str = "analytics-service-group"
    kafka_topic_enrollment_created: str = "enrollment.created"
    kafka_topic_progress_updated: str = "progress.updated"
    kafka_topic_course_published: str = "course.published"
    kafka_topic_ai_interaction: str = "ai.interaction"

    # Application
    debug: bool = True

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()
