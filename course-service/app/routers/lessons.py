"""
Lesson Management API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.core.database import get_db
from app.dependencies import get_current_instructor
from app.schemas.lesson import LessonCreate, LessonUpdate, LessonOut
from app.crud import course as course_crud
from app.crud import module as module_crud
from app.crud import lesson as lesson_crud

router = APIRouter(
    prefix="/courses/{course_id}/modules/{module_id}/lessons",
    tags=["lessons"]
)


@router.post("/", response_model=LessonOut, status_code=status.HTTP_201_CREATED)
async def create_lesson(
    course_id: int,
    module_id: int,
    lesson_data: LessonCreate,
    current_user: dict = Depends(get_current_instructor),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a lesson within a module
    """
    # Verify course ownership
    course = await course_crud.get_course_by_id(db, course_id)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )

    if course.instructor_id != current_user["user_id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only add lessons to your own courses"
        )

    # Verify module exists and belongs to course
    module = await module_crud.get_module_by_id(db, module_id)
    if not module or module.course_id != course_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Module not found"
        )

    lesson = await lesson_crud.create_lesson(db, lesson_data, module_id)
    return lesson


@router.get("/", response_model=List[LessonOut])
async def list_lessons(
    course_id: int,
    module_id: int,
    current_user: dict = Depends(get_current_instructor),
    db: AsyncSession = Depends(get_db)
):
    """
    List all lessons in a module
    """
    # Verify module exists
    module = await module_crud.get_module_by_id(db, module_id)
    if not module or module.course_id != course_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Module not found"
        )

    lessons = await lesson_crud.get_lessons_by_module(db, module_id)
    return lessons


@router.get("/{lesson_id}", response_model=LessonOut)
async def get_lesson(
    course_id: int,
    module_id: int,
    lesson_id: int,
    current_user: dict = Depends(get_current_instructor),
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific lesson
    """
    lesson = await lesson_crud.get_lesson_by_id(db, lesson_id)
    if not lesson or lesson.module_id != module_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found"
        )

    return lesson


@router.put("/{lesson_id}", response_model=LessonOut)
async def update_lesson(
    course_id: int,
    module_id: int,
    lesson_id: int,
    lesson_data: LessonUpdate,
    current_user: dict = Depends(get_current_instructor),
    db: AsyncSession = Depends(get_db)
):
    """
    Update a lesson
    """
    # Verify course ownership
    course = await course_crud.get_course_by_id(db, course_id)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )

    if course.instructor_id != current_user["user_id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update lessons in your own courses"
        )

    # Get and update lesson
    lesson = await lesson_crud.get_lesson_by_id(db, lesson_id)
    if not lesson or lesson.module_id != module_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found"
        )

    updated_lesson = await lesson_crud.update_lesson(db, lesson, lesson_data)
    return updated_lesson


@router.delete("/{lesson_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_lesson(
    course_id: int,
    module_id: int,
    lesson_id: int,
    current_user: dict = Depends(get_current_instructor),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a lesson
    """
    # Verify course ownership
    course = await course_crud.get_course_by_id(db, course_id)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )

    if course.instructor_id != current_user["user_id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete lessons from your own courses"
        )

    # Get and delete lesson
    lesson = await lesson_crud.get_lesson_by_id(db, lesson_id)
    if not lesson or lesson.module_id != module_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found"
        )

    await lesson_crud.delete_lesson(db, lesson)
