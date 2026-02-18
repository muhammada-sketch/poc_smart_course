"""
Users router for User Service
Aligned with SmartCourse assignment - Week 1: User profile and role management

Endpoints:
- GET /users/me: Get current user profile (protected)
- GET /users/{id}: Get user metadata (for other services)
- PATCH /users/{id}/role: Update user role (admin-only)
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.user import UserOut, UserRoleUpdate
from app.crud.user import get_user_by_id, update_user_role
from app.dependencies import get_current_active_user, get_admin_user
from app.models.user import User

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=UserOut)
async def get_current_user_profile(
    current_user: User = Depends(get_current_active_user)
):
    """
    Get current authenticated user's profile
    Protected endpoint - requires valid JWT token

    Args:
        current_user: Current user from JWT token

    Returns:
        User profile data
    """
    return current_user


@router.get("/{user_id}", response_model=UserOut)
async def get_user_metadata(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get user metadata by ID
    Internal/metadata endpoint for other services
    Protected - requires authentication

    Future enhancement: Use API key for inter-service auth

    Args:
        user_id: ID of user to retrieve
        db: Database session
        current_user: Current authenticated user

    Returns:
        User metadata

    Raises:
        HTTPException 404: If user not found
    """
    user = await get_user_by_id(db, user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return user


@router.patch("/{user_id}/role", response_model=UserOut)
async def update_role(
    user_id: int,
    role_data: UserRoleUpdate,
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(get_admin_user)
):
    """
    Update user role
    Admin-only endpoint - requires admin privileges

    Args:
        user_id: ID of user to update
        role_data: New role data
        db: Database session
        admin_user: Current admin user (from dependency)

    Returns:
        Updated user data

    Raises:
        HTTPException 404: If user not found
        HTTPException 403: If current user is not admin
    """
    # only allow role based permissions -> RBAC
    user = await update_user_role(db, user_id, role_data.role)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return user
