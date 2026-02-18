"""
Enrollment Model - student enrollment records with idempotent constraints
"""
from sqlalchemy import Column, Integer, String, Enum as SQLEnum, DateTime, Index
from sqlalchemy.sql import func
from datetime import datetime
from enum import Enum
from app.core.database import Base


class EnrollmentStatus(str, Enum):
    """Enrollment lifecycle status"""
    ENROLLED = "ENROLLED"           # Just enrolled, starting
    IN_PROGRESS = "IN_PROGRESS"     # Student has started lessons
    COMPLETED = "COMPLETED"         # All lessons completed


class Enrollment(Base):
    """
    Student enrollment in a course with progress tracking
    Prevents duplicates via unique constraint on (user_id, course_id)
    """
    __tablename__ = "enrollments"

    id = Column(Integer, primary_key=True, index=True)

    # Foreign keys (user_id from User Service, course_id from Course Service)
    user_id = Column(Integer, nullable=False, index=True)
    course_id = Column(Integer, nullable=False, index=True)

    status = Column(
        SQLEnum(EnrollmentStatus),
        default=EnrollmentStatus.ENROLLED,
        nullable=False
    )

    workflow_id = Column(String(100), nullable=True)

    enrolled_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Composite unique index to prevent duplicate enrollments
    __table_args__ = (
        Index('idx_user_course', 'user_id', 'course_id', unique=True),
        Index('idx_user_enrollments', 'user_id'),
        Index('idx_course_enrollments', 'course_id'),
    )
