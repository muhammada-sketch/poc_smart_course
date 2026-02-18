"""
Security module for Course Management Service
Aligned with SmartCourse assignment - Reuse JWT validation from User Service

Key requirement: Validate JWT locally, NO HTTP calls to User Service
Uses same JWT_SECRET_KEY and HS256 algorithm as User Service
"""
from typing import Optional
from jose import JWTError, jwt
from app.core.config import get_settings

settings = get_settings()


def verify_token(token: str) -> Optional[dict]:
    """
    Verify and decode a JWT token

    Reuses same logic as User Service:
    - Same JWT_SECRET_KEY (shared via environment)
    - Same HS256 algorithm
    - Returns payload with user_id, email, role

    Args:
        token: JWT token string from Authorization header

    Returns:
        Decoded token payload if valid, None otherwise
        Payload contains: {"user_id": int, "email": str, "role": str, "exp": timestamp}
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
