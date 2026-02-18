"""Pydantic schemas for Module"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class ModuleBase(BaseModel):
    """Base module schema"""
    title: str = Field(..., min_length=3, max_length=255)
    order: int = Field(default=0, ge=0)


class ModuleCreate(ModuleBase):
    """Schema for creating a module"""
    pass


class ModuleUpdate(BaseModel):
    """Schema for updating a module"""
    title: Optional[str] = Field(None, min_length=3, max_length=255)
    order: Optional[int] = Field(None, ge=0)


class ModuleOut(ModuleBase):
    """Schema for module output"""
    id: int
    course_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
