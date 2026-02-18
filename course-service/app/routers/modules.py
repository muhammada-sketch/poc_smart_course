"""
Module Management API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.core.database import get_db
from app.dependencies import get_current_instructor
from app.schemas.module import ModuleCreate, ModuleUpdate, ModuleOut
from app.crud import course as course_crud
from app.crud import module as module_crud

router = APIRouter(prefix="/courses/{course_id}/modules", tags=["modules"])


@router.post("/", response_model=ModuleOut, status_code=status.HTTP_201_CREATED)
async def create_module(
    course_id: int,
    module_data: ModuleCreate,
    current_user: dict = Depends(get_current_instructor),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a module within a course
    """
    # Verify course exists and user owns it
    course = await course_crud.get_course_by_id(db, course_id)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )

    if course.instructor_id != current_user["user_id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only add modules to your own courses"
        )

    module = await module_crud.create_module(db, module_data, course_id)
    return module


@router.get("/", response_model=List[ModuleOut])
async def list_modules(
    course_id: int,
    current_user: dict = Depends(get_current_instructor),
    db: AsyncSession = Depends(get_db)
):
    """
    List all modules in a course
    """
    # Verify course exists
    course = await course_crud.get_course_by_id(db, course_id)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )

    modules = await module_crud.get_modules_by_course(db, course_id)
    return modules


@router.get("/{module_id}", response_model=ModuleOut)
async def get_module(
    course_id: int,
    module_id: int,
    current_user: dict = Depends(get_current_instructor),
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific module
    """
    module = await module_crud.get_module_by_id(db, module_id)
    if not module or module.course_id != course_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Module not found"
        )

    return module


@router.put("/{module_id}", response_model=ModuleOut)
async def update_module(
    course_id: int,
    module_id: int,
    module_data: ModuleUpdate,
    current_user: dict = Depends(get_current_instructor),
    db: AsyncSession = Depends(get_db)
):
    """
    Update a module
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
            detail="You can only update modules in your own courses"
        )

    # Get and update module
    module = await module_crud.get_module_by_id(db, module_id)
    if not module or module.course_id != course_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Module not found"
        )

    updated_module = await module_crud.update_module(db, module, module_data)
    return updated_module


@router.delete("/{module_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_module(
    course_id: int,
    module_id: int,
    current_user: dict = Depends(get_current_instructor),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a module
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
            detail="You can only delete modules from your own courses"
        )

    # Get and delete module
    module = await module_crud.get_module_by_id(db, module_id)
    if not module or module.course_id != course_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Module not found"
        )

    await module_crud.delete_module(db, module)
