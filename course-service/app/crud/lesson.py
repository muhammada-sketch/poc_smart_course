"""
CRUD operations for Lesson model
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from app.models.lesson import Lesson
from app.schemas.lesson import LessonCreate, LessonUpdate


async def create_lesson(db: AsyncSession, lesson_data: LessonCreate, module_id: int) -> Lesson:
    """Create a new lesson"""
    lesson = Lesson(
        **lesson_data.model_dump(),
        module_id=module_id
    )
    db.add(lesson)
    await db.commit()
    await db.refresh(lesson)
    return lesson


async def get_lesson_by_id(db: AsyncSession, lesson_id: int) -> Optional[Lesson]:
    """Get lesson by ID"""
    result = await db.execute(
        select(Lesson).where(Lesson.id == lesson_id)
    )
    return result.scalar_one_or_none()


async def get_lessons_by_module(db: AsyncSession, module_id: int) -> List[Lesson]:
    """Get all lessons for a module"""
    result = await db.execute(
        select(Lesson)
        .where(Lesson.module_id == module_id)
        .order_by(Lesson.order)
    )
    return list(result.scalars().all())


async def update_lesson(
    db: AsyncSession,
    lesson: Lesson,
    lesson_data: LessonUpdate
) -> Lesson:
    """Update lesson fields"""
    update_data = lesson_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(lesson, field, value)

    await db.commit()
    await db.refresh(lesson)
    return lesson


async def delete_lesson(db: AsyncSession, lesson: Lesson) -> None:
    """Delete a lesson"""
    await db.delete(lesson)
    await db.commit()
