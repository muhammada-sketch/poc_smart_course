"""
Event schemas for Kafka messages
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict, Any


class BaseEvent(BaseModel):
    """Base event schema"""
    event_type: str
    event_id: str
    timestamp: datetime
    version: str = "1.0"


class EnrollmentCreatedEvent(BaseEvent):
    """
    Enrollment created event
    """
    event_type: str = "enrollment.created"
    data: Dict[str, Any] = Field(..., description="Enrollment data")

    class Config:
        json_schema_extra = {
            "example": {
                "event_type": "enrollment.created",
                "event_id": "enroll-1-1234567890",
                "timestamp": "2026-02-12T15:52:18Z",
                "version": "1.0",
                "data": {
                    "enrollment_id": 1,
                    "user_id": 10,
                    "course_id": 6,
                    "enrolled_at": "2026-02-12T15:52:18Z"
                }
            }
        }


class ProgressUpdatedEvent(BaseEvent):
    """
    Progress updated event
    """
    event_type: str = "progress.updated"
    data: Dict[str, Any] = Field(..., description="Progress data")

    class Config:
        json_schema_extra = {
            "example": {
                "event_type": "progress.updated",
                "event_id": "progress-1-1234567890",
                "timestamp": "2026-02-12T16:00:00Z",
                "version": "1.0",
                "data": {
                    "enrollment_id": 1,
                    "user_id": 10,
                    "lesson_id": 5,
                    "completed": True,
                    "completed_at": "2026-02-12T16:00:00Z"
                }
            }
        }


class CoursePublishedEvent(BaseEvent):
    """
    Course published event
    """
    event_type: str = "course.published"
    data: Dict[str, Any] = Field(..., description="Course data")

    class Config:
        json_schema_extra = {
            "example": {
                "event_type": "course.published",
                "event_id": "course-6-1234567890",
                "timestamp": "2026-02-12T14:00:00Z",
                "version": "1.0",
                "data": {
                    "course_id": 6,
                    "instructor_id": 11,
                    "title": "Python Basics",
                    "published_at": "2026-02-12T14:00:00Z"
                }
            }
        }


class AIInteractionEvent(BaseEvent):
    """
    AI interaction event
    """
    event_type: str = "ai.interaction"
    data: Dict[str, Any] = Field(..., description="AI interaction data")

    class Config:
        json_schema_extra = {
            "example": {
                "event_type": "ai.interaction",
                "event_id": "ai-123-1234567890",
                "timestamp": "2026-02-12T17:00:00Z",
                "version": "1.0",
                "data": {
                    "user_id": 10,
                    "interaction_type": "question",
                    "course_id": 6
                }
            }
        }
