"""
Pydantic schemas for User Service
Aligned with SmartCourse assignment - Request/Response validation
"""
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional
from app.models.user import UserRole


# ==================== User Schemas ====================

class UserBase(BaseModel):
    """Base user schema with common fields"""
    email: EmailStr
    name: Optional[str] = None


class UserCreate(UserBase):
    """
    Schema for user registration
    POST /register endpoint
    Default role is 'student' as per assignment
    """
    password: str = Field(..., min_length=8, description="Password must be at least 8 characters")
    role: UserRole = Field(default=UserRole.STUDENT, description="User role (student/instructor/admin)")


class UserUpdate(BaseModel):
    """Schema for updating user profile"""
    name: Optional[str] = None


class UserRoleUpdate(BaseModel):
    """
    Schema for admin role updates
    PATCH /users/{id}/role endpoint
    """
    role: UserRole


class UserOut(UserBase):
    """
    Schema for user output - excludes password
    Used in GET /users/me and GET /users/{id} responses
    """
    id: int
    role: UserRole
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ==================== Authentication Schemas ====================

class Token(BaseModel):
    """
    JWT token response schema
    POST /login endpoint response
    """
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """
    Decoded token data schema
    Used internally for token validation
    """
    user_id: Optional[int] = None
    email: Optional[str] = None
    role: Optional[str] = None


class LoginRequest(BaseModel):
    """
    Login request schema
    POST /login endpoint
    """
    email: EmailStr
    password: str
