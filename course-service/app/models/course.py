"""
Course model for Course Management Service
Aligned with SmartCourse assignment - lines 66-75, 120-127

Owns:
- Course metadata (title, description, tags, difficulty, category)
- Publishing state (DRAFT, PUBLISHING, READY)
- Instructor ownership (instructor_id FK to users table)
"""
from sqlalchemy import Column, Integer, String, DateTime, Enum as SQLEnum, ForeignKey, ARRAY, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.core.database import Base


class CourseStatus(str, enum.Enum):
    """
    Course publishing status
    Requirement from document (line 199): Course is marked as READY after publishing
    """
    DRAFT = "DRAFT"          # Initial state, being edited
    PUBLISHING = "PUBLISHING"  # Workflow in progress
    READY = "READY"          # Published and available


class CourseDifficulty(str, enum.Enum):
    """Course difficulty levels"""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class Course(Base):
    """
    Course model - represents courses in SmartCourse

    Responsibilities (from assignment line 68-71):
    - Course creation and updates
    - Module & lesson management (via relationships)
    - Content storage (Markdown in lessons)
    - Course publishing workflow initiation
    """
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)

    # Instructor ownership - FK to users.id from User Service
    instructor_id = Column(Integer, nullable=False, index=True)

    # Course metadata (from assignment line 122)
    tags = Column(ARRAY(String), default=list)  # e.g., ['python', 'web-development']
    difficulty = Column(
        SQLEnum(CourseDifficulty),
        default=CourseDifficulty.BEGINNER,
        nullable=False
    )
    category = Column(String(100), nullable=True, index=True)  # e.g., 'Programming', 'Design'

    # Publishing state (from assignment line 193-199)
    status = Column(
        SQLEnum(CourseStatus),
        default=CourseStatus.DRAFT,
        nullable=False,
        index=True
    )

    # Workflow tracking
    workflow_id = Column(String(100), nullable=True)  # Temporal workflow ID

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    published_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    modules = relationship("Module", back_populates="course", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Course(id={self.id}, title={self.title}, status={self.status})>"
