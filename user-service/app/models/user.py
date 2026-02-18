"""
User model for User Service
Aligned with SmartCourse assignment - Week 1: User Service foundations

Owns:
- User profiles (id, email, name, password)
- Role mappings (student, instructor, admin)
"""
from sqlalchemy import Column, Integer, String, DateTime, Enum as SQLEnum
from sqlalchemy.sql import func
from datetime import datetime
import enum
from app.database import Base


class UserRole(str, enum.Enum):
    """
    User roles as per assignment requirements
    Default role for new users is 'student'
    """
    STUDENT = "student"
    INSTRUCTOR = "instructor"
    ADMIN = "admin"


class User(Base):
    """
    User model - represents authenticated users in SmartCourse

    Responsibilities:
    - Store user credentials (email, hashed_password)
    - Manage user roles (student/instructor/admin)
    - Track account creation timestamps
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    name = Column(String, nullable=True)
    role = Column(
        SQLEnum(UserRole),
        default=UserRole.STUDENT,
        nullable=False,
        index=True
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, role={self.role})>"
