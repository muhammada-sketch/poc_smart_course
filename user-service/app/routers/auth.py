"""
Authentication router for User Service
Aligned with SmartCourse assignment - Week 1: User registration and login

Endpoints:
- POST /register: Create new user (default role: student)
- POST /login: Authenticate and return JWT token
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.user import UserCreate, UserOut, LoginRequest, Token
from app.crud.user import create_user, get_user_by_email, authenticate_user
from app.core.security import create_access_token

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Register a new user
    Default role is 'student' as per assignment requirements

    Args:
        user_data: UserCreate schema with email, password, optional name
        db: Database session

    Returns:
        Created user object (without password)

    Raises:
        HTTPException 400: If email already exists
    """
    # Check if user already exists
    existing_user = await get_user_by_email(db, user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Create user with specified role (defaults to 'student')
    user = await create_user(
        db=db,
        email=user_data.email,
        password=user_data.password,
        name=user_data.name,
        role=user_data.role
    )

    return user


@router.post("/login", response_model=Token)
async def login(
    login_data: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Authenticate user and return JWT access token
    Token expires in 30 minutes (configurable via JWT_ACCESS_TOKEN_EXPIRE_MINUTES)

    Args:
        login_data: LoginRequest with email and password
        db: Database session

    Returns:
        JWT access token with user metadata

    Raises:
        HTTPException 401: If credentials are invalid
    """
    user = await authenticate_user(db, login_data.email, login_data.password)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Create JWT token with user metadata
    access_token = create_access_token(
        data={
            "user_id": user.id,
            "email": user.email,
            "role": user.role.value
        }
    )

    return {"access_token": access_token, "token_type": "bearer"}
