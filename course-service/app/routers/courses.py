"""
Course Management API endpoints
Instructor-only operations with Redis caching
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.core.database import get_db
from app.dependencies import get_current_instructor, get_current_user
from app.schemas.course import CourseCreate, CourseUpdate, CourseOut, PublishResponse
from app.models.course import CourseStatus
from app.crud import course as course_crud
from app.core.cache import get_cached, set_cached, delete_cached
from app.services.publishing import start_publishing_workflow
from app.services.events import emit_course_published
import json
from datetime import datetime

router = APIRouter(prefix="/courses", tags=["courses"])


def _course_to_cache_dict(course) -> dict:
    """
    Convert course model to dictionary for caching
    Helper function to ensure consistent cache format
    """
    return {
        "id": course.id,
        "instructor_id": course.instructor_id,
        "title": course.title,
        "description": course.description,
        "tags": course.tags,
        "difficulty": course.difficulty.value,
        "category": course.category,
        "status": course.status.value,
        "workflow_id": course.workflow_id,
        "created_at": course.created_at.isoformat(),
        "updated_at": course.updated_at.isoformat() if course.updated_at else None,
        "published_at": course.published_at.isoformat() if course.published_at else None
    }


@router.post("/", response_model=CourseOut, status_code=status.HTTP_201_CREATED)
async def create_course(
    course_data: CourseCreate,
    current_user: dict = Depends(get_current_instructor),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new course (instructor only)
    Write-Through Cache: Write to DB + Write to cache
    """
    # Write to database
    course = await course_crud.create_course(
        db=db,
        course_data=course_data,
        instructor_id=current_user["user_id"]
    )

    # Write-Through: Immediately write to cache
    cache_key = f"course:{course.id}"
    course_dict = _course_to_cache_dict(course)
    await set_cached(cache_key, course_dict)

    return course


@router.get("/{course_id}", response_model=CourseOut)
async def get_course(
    course_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get course by ID with Redis write-through caching
    """
    # Try to get from cache first
    cache_key = f"course:{course_id}"
    cached_data = await get_cached(cache_key)

    if cached_data:
        return cached_data

    # Not in cache, fetch from database
    course = await course_crud.get_course_by_id(db, course_id)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )

    # Convert to dict for caching
    course_dict = _course_to_cache_dict(course)

    # Write to cache
    await set_cached(cache_key, course_dict)

    return course


@router.get("/", response_model=List[CourseOut])
async def list_courses(
    skip: int = 0,
    limit: int = 100,
    my_courses: bool = False,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List courses with optional filtering
    If my_courses=true, show only current user's courses
    """
    instructor_id = current_user["user_id"] if my_courses else None
    courses = await course_crud.get_courses(
        db=db,
        skip=skip,
        limit=limit,
        instructor_id=instructor_id
    )
    return courses


@router.put("/{course_id}", response_model=CourseOut)
async def update_course(
    course_id: int,
    course_data: CourseUpdate,
    current_user: dict = Depends(get_current_instructor),
    db: AsyncSession = Depends(get_db)
):
    """
    Update course (instructor must own the course)
    """
    course = await course_crud.get_course_by_id(db, course_id)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )

    # Check ownership
    if course.instructor_id != current_user["user_id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own courses"
        )

    # Write-Through: Update database + Update cache
    updated_course = await course_crud.update_course(db, course, course_data)

    # Write-Through: Update cache with new data (not invalidate!)
    cache_key = f"course:{course_id}"
    course_dict = _course_to_cache_dict(updated_course)
    await set_cached(cache_key, course_dict)

    return updated_course


@router.post("/{course_id}/publish", response_model=PublishResponse)
async def publish_course(
    course_id: int,
    current_user: dict = Depends(get_current_instructor),
    db: AsyncSession = Depends(get_db)
):
    """
    Publish course - triggers Temporal workflow
    """
    course = await course_crud.get_course_by_id(db, course_id)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )

    # Check ownership
    if course.instructor_id != current_user["user_id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only publish your own courses"
        )

    # Check status
    if course.status == CourseStatus.PUBLISHING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Course is already being published"
        )

    if course.status == CourseStatus.READY:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Course is already published"
        )

    # Start publishing workflow
    try:
        workflow_id = await start_publishing_workflow(
            course_id=course_id,
            instructor_id=current_user["user_id"]
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start publishing workflow: {str(e)}"
        )

    # Write-Through: Update database + Update cache
    updated_course = await course_crud.update_course_status(
        db=db,
        course=course,
        status=CourseStatus.PUBLISHING,
        workflow_id=workflow_id
    )

    # Write-Through: Update cache with new status
    cache_key = f"course:{course_id}"
    course_dict = _course_to_cache_dict(updated_course)
    await set_cached(cache_key, course_dict)

    # Note: In full workflow, this will be called from workflow completion
    await emit_course_published(
        course_id=course_id,
        instructor_id=current_user["user_id"],
        title=course.title,
        status=updated_course.status.value,
        published_at=datetime.now()
    )

    return PublishResponse(
        message="Course publishing initiated",
        course_id=course_id,
        workflow_id=workflow_id,
        status=updated_course.status
    )


@router.delete("/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_course(
    course_id: int,
    current_user: dict = Depends(get_current_instructor),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete course (instructor must own the course)
    """
    course = await course_crud.get_course_by_id(db, course_id)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )

    # Check ownership
    if course.instructor_id != current_user["user_id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own courses"
        )

    await course_crud.delete_course(db, course)

    # Invalidate cache
    await delete_cached(f"course:{course_id}")
