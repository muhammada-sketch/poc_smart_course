"""
Pydantic schemas for Progress
"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class ProgressUpdate(BaseModel):
    """
    Schema for updating progress (marking lesson complete)
    """
    completed: bool = True


class ProgressOut(BaseModel):
    """
    Schema for progress output
    """
    id: int
    enrollment_id: int
    lesson_id: int
    completed: bool
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
