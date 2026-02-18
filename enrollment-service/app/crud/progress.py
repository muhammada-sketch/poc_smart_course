"""
CRUD operations for Progress model
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional
from datetime import datetime, timezone
from app.models.progress import Progress


async def create_progress_record(
    db: AsyncSession,
    enrollment_id: int,
    lesson_id: int
) -> Progress:
    """
    Create a progress record for a lesson
    """
    progress = Progress(
        enrollment_id=enrollment_id,
        lesson_id=lesson_id,
        completed=False
    )
    db.add(progress)
    await db.commit()
    await db.refresh(progress)
    return progress


async def get_progress_by_enrollment_and_lesson(
    db: AsyncSession,
    enrollment_id: int,
    lesson_id: int
) -> Optional[Progress]:
    """Get specific progress record"""
    result = await db.execute(
        select(Progress).where(
            Progress.enrollment_id == enrollment_id,
            Progress.lesson_id == lesson_id
        )
    )
    return result.scalar_one_or_none()


async def get_enrollment_progress(
    db: AsyncSession,
    enrollment_id: int
) -> List[Progress]:
    """
    Get all progress records for an enrollment
    """
    result = await db.execute(
        select(Progress)
        .where(Progress.enrollment_id == enrollment_id)
        .order_by(Progress.lesson_id)
    )
    return list(result.scalars().all())


async def mark_lesson_complete(
    db: AsyncSession,
    progress: Progress
) -> Progress:
    """
    Mark a lesson as complete
    """
    progress.completed = True
    progress.completed_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(progress)
    return progress


async def count_completed_lessons(
    db: AsyncSession,
    enrollment_id: int
) -> int:
    """Count completed lessons for an enrollment"""
    result = await db.execute(
        select(func.count(Progress.id)).where(
            Progress.enrollment_id == enrollment_id,
            Progress.completed == True
        )
    )
    return result.scalar() or 0


async def initialize_progress_for_course(
    db: AsyncSession,
    enrollment_id: int,
    lesson_ids: List[int]
) -> List[Progress]:
    """
    Initialize progress records for all lessons in a course
    """
    progress_records = []
    for lesson_id in lesson_ids:
        # Check if progress already exists
        existing = await get_progress_by_enrollment_and_lesson(
            db, enrollment_id, lesson_id
        )
        if not existing:
            progress = Progress(
                enrollment_id=enrollment_id,
                lesson_id=lesson_id,
                completed=False
            )
            db.add(progress)
            progress_records.append(progress)

    await db.commit()
    return progress_records
