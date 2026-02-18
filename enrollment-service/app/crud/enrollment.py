"""
CRUD operations for Enrollment model
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional
from datetime import datetime, timezone
from app.models.enrollment import Enrollment, EnrollmentStatus
from app.schemas.enrollment import EnrollmentCreate


async def create_enrollment(
    db: AsyncSession,
    enrollment_data: EnrollmentCreate,
    user_id: int
) -> Enrollment:
    """
    Create a new enrollment
    """
    enrollment = Enrollment(
        user_id=user_id,
        course_id=enrollment_data.course_id,
        status=EnrollmentStatus.ENROLLED
    )
    db.add(enrollment)
    await db.commit()
    await db.refresh(enrollment)
    return enrollment


async def get_enrollment_by_id(
    db: AsyncSession,
    enrollment_id: int
) -> Optional[Enrollment]:
    """Get enrollment by ID"""
    result = await db.execute(
        select(Enrollment).where(Enrollment.id == enrollment_id)
    )
    return result.scalar_one_or_none()


async def get_enrollment_by_user_and_course(
    db: AsyncSession,
    user_id: int,
    course_id: int
) -> Optional[Enrollment]:
    """
    Get enrollment by user and course
    """
    result = await db.execute(
        select(Enrollment).where(
            Enrollment.user_id == user_id,
            Enrollment.course_id == course_id
        )
    )
    return result.scalar_one_or_none()


async def get_user_enrollments(
    db: AsyncSession,
    user_id: int,
    skip: int = 0,
    limit: int = 100
) -> List[Enrollment]:
    """
    Get all enrollments for a user
    """
    result = await db.execute(
        select(Enrollment)
        .where(Enrollment.user_id == user_id)
        .order_by(Enrollment.enrolled_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())


async def update_enrollment_status(
    db: AsyncSession,
    enrollment: Enrollment,
    status: EnrollmentStatus,
    workflow_id: Optional[str] = None
) -> Enrollment:
    """
    Update enrollment status
    """
    enrollment.status = status
    if workflow_id:
        enrollment.workflow_id = workflow_id
    if status == EnrollmentStatus.COMPLETED:
        enrollment.completed_at = datetime.now(timezone.utc)

    await db.commit()
    await db.refresh(enrollment)
    return enrollment


async def count_course_enrollments(
    db: AsyncSession,
    course_id: int
) -> int:
    """
    Count total enrollments for a course
    """
    result = await db.execute(
        select(func.count(Enrollment.id)).where(Enrollment.course_id == course_id)
    )
    return result.scalar() or 0
