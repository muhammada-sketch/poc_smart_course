"""
Progress Model - tracks lesson completion within enrollments
"""
from sqlalchemy import Column, Integer, Boolean, DateTime, ForeignKey, Index
from sqlalchemy.sql import func
from app.core.database import Base


class Progress(Base):
    """Lesson completion tracking for student enrollments"""
    __tablename__ = "progress"

    id = Column(Integer, primary_key=True, index=True)

    # Foreign keys
    enrollment_id = Column(
        Integer,
        ForeignKey("enrollments.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    lesson_id = Column(Integer, nullable=False, index=True)  # From Course Service

    # Completion status
    completed = Column(Boolean, default=False, nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Composite unique index to prevent duplicate progress records
    __table_args__ = (
        Index('idx_enrollment_lesson', 'enrollment_id', 'lesson_id', unique=True),
    )
