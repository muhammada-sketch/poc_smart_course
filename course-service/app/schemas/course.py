"""
Pydantic schemas for Course Management Service
Request/Response validation
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from app.models.course import CourseStatus, CourseDifficulty


class CourseBase(BaseModel):
    """Base course schema"""
    title: str = Field(..., min_length=3, max_length=255)
    description: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    difficulty: CourseDifficulty = CourseDifficulty.BEGINNER
    category: Optional[str] = None


class CourseCreate(CourseBase):
    """Schema for creating a course"""
    pass


class CourseUpdate(BaseModel):
    """Schema for updating a course"""
    title: Optional[str] = Field(None, min_length=3, max_length=255)
    description: Optional[str] = None
    tags: Optional[List[str]] = None
    difficulty: Optional[CourseDifficulty] = None
    category: Optional[str] = None


class CourseOut(CourseBase):
    """Schema for course output"""
    id: int
    instructor_id: int
    status: CourseStatus
    workflow_id: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    published_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class PublishResponse(BaseModel):
    """Response for publish action"""
    message: str
    course_id: int
    workflow_id: str
    status: CourseStatus
