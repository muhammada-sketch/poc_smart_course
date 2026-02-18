"""
Pydantic schemas for Enrollment
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from app.models.enrollment import EnrollmentStatus


class EnrollmentCreate(BaseModel):
    """
    Schema for creating an enrollment
    """
    course_id: int = Field(..., description="Course ID to enroll in")


class EnrollmentOut(BaseModel):
    """
    Schema for enrollment output
    """
    id: int
    user_id: int
    course_id: int
    status: EnrollmentStatus
    workflow_id: Optional[str] = None
    enrolled_at: datetime
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ProgressInfo(BaseModel):
    """
    Progress information for a single lesson
    """
    lesson_id: int
    completed: bool
    completed_at: Optional[datetime] = None


class EnrollmentWithProgress(BaseModel):
    """
    Enrollment with progress details
    """
    enrollment: EnrollmentOut
    progress: List[ProgressInfo]
    total_lessons: int
    completed_lessons: int
    completion_percentage: float


class EnrollmentComplete(BaseModel):
    """
    Response for completing an enrollment
    """
    message: str
    enrollment_id: int
    status: EnrollmentStatus
    completed_at: datetime
