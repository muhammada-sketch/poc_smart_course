"""
JWT Security Module for Enrollment Service
Reuses same JWT validation logic as user-service and course-service
"""
from jose import jwt, JWTError
from typing import Optional
from app.core.config import get_settings

settings = get_settings()


def verify_token(token: str) -> Optional[dict]:
    """
    Verify JWT token and extract payload
    No HTTP calls to User Service - local validation using shared secret

    Args:
        token: JWT token string

    Returns:
        dict with user_id, email, role if valid, None otherwise
    """
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm]
        )
        return payload
    except JWTError:
        return None
