"""
Authentication dependencies for User Service
Aligned with SmartCourse assignment - Role-based access control

Provides:
- get_current_user: Extract and validate JWT token
- get_current_active_user: Ensures user is active (extendable)
- get_admin_user: Admin-only endpoint protection
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from fastapi.security.http import HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.database import get_db
from app.core.security import verify_token
from app.crud.user import get_user_by_id
from app.models.user import User, UserRole

# HTTPBearer scheme for JWT token extraction
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> User:
    """
    Dependency to get current authenticated user from JWT token
    Used in protected endpoints

    Args:
        credentials: HTTP Bearer token credentials
        db: Database session

    Returns:
        User object if token is valid

    Raises:
        HTTPException: If token is invalid or user not found
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    token = credentials.credentials
    payload = verify_token(token)

    if payload is None:
        raise credentials_exception

    user_id: Optional[int] = payload.get("user_id")

    if user_id is None:
        raise credentials_exception

    user = await get_user_by_id(db, user_id)

    if user is None:
        raise credentials_exception

    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency to get current active user
    Extendable to add 'is_active' field checks in future

    Args:
        current_user: User from get_current_user dependency

    Returns:
        User object if active
    """
    # For MVP, all users are considered active
    # Future: Add is_active field and check
    return current_user


async def get_admin_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency for admin-only endpoints
    Used in PATCH /users/{id}/role endpoint

    Args:
        current_user: User from get_current_user dependency

    Returns:
        User object if user is admin

    Raises:
        HTTPException: If user is not an admin
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )

    return current_user
