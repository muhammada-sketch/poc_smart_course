"""Pydantic schemas for Lesson"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict, Any


class LessonBase(BaseModel):
    """Base lesson schema"""
    title: str = Field(..., min_length=3, max_length=255)
    content: Optional[str] = None  # Markdown content
    order: int = Field(default=0, ge=0)
    asset_metadata: Dict[str, Any] = Field(default_factory=dict)


class LessonCreate(LessonBase):
    """Schema for creating a lesson"""
    pass


class LessonUpdate(BaseModel):
    """Schema for updating a lesson"""
    title: Optional[str] = Field(None, min_length=3, max_length=255)
    content: Optional[str] = None
    order: Optional[int] = Field(None, ge=0)
    asset_metadata: Optional[Dict[str, Any]] = None


class LessonOut(LessonBase):
    """Schema for lesson output"""
    id: int
    module_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
