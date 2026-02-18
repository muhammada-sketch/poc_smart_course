"""
Analytics Service Models
"""
from sqlalchemy import Column, Integer, String, Float, Date, DateTime, func, Index, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from app.core.database import Base


class UserStats(Base):
    """
    User statistics tracking
    """
    __tablename__ = "user_stats"

    id = Column(Integer, primary_key=True, index=True)
    total_students = Column(Integer, default=0, nullable=False)
    total_instructors = Column(Integer, default=0, nullable=False)
    total_admins = Column(Integer, default=0, nullable=False)
    last_updated = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class CourseStats(Base):
    """
    Course statistics tracking
    """
    __tablename__ = "course_stats"

    id = Column(Integer, primary_key=True, index=True)
    total_courses = Column(Integer, default=0, nullable=False)
    total_published_courses = Column(Integer, default=0, nullable=False)
    total_draft_courses = Column(Integer, default=0, nullable=False)
    last_updated = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class EnrollmentStats(Base):
    """
    Daily enrollment statistics (time-series)
    """
    __tablename__ = "enrollment_stats"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False, unique=True, index=True)
    new_enrollments = Column(Integer, default=0, nullable=False)
    total_enrollments = Column(Integer, default=0, nullable=False)
    active_enrollments = Column(Integer, default=0, nullable=False)
    completed_enrollments = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        Index('idx_enrollment_stats_date', 'date'),
    )


class CompletionStats(Base):
    """
    Completion rate statistics
    """
    __tablename__ = "completion_stats"

    id = Column(Integer, primary_key=True, index=True)
    total_enrollments = Column(Integer, default=0, nullable=False)
    completed_enrollments = Column(Integer, default=0, nullable=False)
    in_progress_enrollments = Column(Integer, default=0, nullable=False)
    completion_rate = Column(Float, default=0.0, nullable=False)  # Percentage
    average_completion_time_days = Column(Float, default=0.0)
    last_updated = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class CoursePopularity(Base):
    """
    Popular courses tracking
    """
    __tablename__ = "course_popularity"

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, nullable=False, unique=True, index=True)
    course_title = Column(String(255))
    enrollment_count = Column(Integer, default=0, nullable=False)
    completion_count = Column(Integer, default=0, nullable=False)
    completion_rate = Column(Float, default=0.0)  # Percentage
    popularity_score = Column(Float, default=0.0, index=True)  # Weighted score
    last_updated = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index('idx_course_popularity_score', 'popularity_score'),
        Index('idx_course_popularity_enrollments', 'enrollment_count'),
    )


class AIUsageStats(Base):
    """
    AI interaction statistics
    """
    __tablename__ = "ai_usage_stats"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False, index=True)
    total_interactions = Column(Integer, default=0, nullable=False)
    unique_users = Column(Integer, default=0, nullable=False)
    total_questions = Column(Integer, default=0, nullable=False)
    total_summaries = Column(Integer, default=0, nullable=False)
    total_quizzes = Column(Integer, default=0, nullable=False)
    extra_metadata = Column(JSONB, default={})  # Renamed from 'metadata' (reserved in SQLAlchemy)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        UniqueConstraint('date', name='uq_ai_usage_date'),
        Index('idx_ai_usage_date', 'date'),
    )
