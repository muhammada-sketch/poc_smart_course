"""
Module model for Course Management Service
Aligned with SmartCourse assignment - line 69, 123

Module = logical grouping of lessons within a course
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Module(Base):
    """
    Module model - represents course modules (sections/chapters)

    Requirement from assignment (line 123):
    "Create modules/lessons"

    Each module belongs to a course and contains multiple lessons
    """
    __tablename__ = "modules"

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False)

    # Order determines sequence within course
    order = Column(Integer, default=0, nullable=False)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    course = relationship("Course", back_populates="modules")
    lessons = relationship("Lesson", back_populates="module", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Module(id={self.id}, title={self.title}, course_id={self.course_id})>"
