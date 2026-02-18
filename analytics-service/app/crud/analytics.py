"""
CRUD operations for analytics
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update
from sqlalchemy.dialects.postgresql import insert
from typing import List, Optional
from datetime import date, datetime
from app.models.metrics import (
    UserStats,
    CourseStats,
    EnrollmentStats,
    CompletionStats,
    CoursePopularity,
    AIUsageStats
)


async def get_or_create_user_stats(db: AsyncSession) -> UserStats:
    """Get or create user stats singleton"""
    result = await db.execute(select(UserStats).limit(1))
    stats = result.scalar_one_or_none()

    if not stats:
        stats = UserStats(total_students=0, total_instructors=0, total_admins=0)
        db.add(stats)
        await db.commit()
        await db.refresh(stats)

    return stats


async def get_or_create_course_stats(db: AsyncSession) -> CourseStats:
    """Get or create course stats singleton"""
    result = await db.execute(select(CourseStats).limit(1))
    stats = result.scalar_one_or_none()

    if not stats:
        stats = CourseStats(total_courses=0, total_published_courses=0, total_draft_courses=0)
        db.add(stats)
        await db.commit()
        await db.refresh(stats)

    return stats


async def get_or_create_completion_stats(db: AsyncSession) -> CompletionStats:
    """Get or create completion stats singleton"""
    result = await db.execute(select(CompletionStats).limit(1))
    stats = result.scalar_one_or_none()

    if not stats:
        stats = CompletionStats(
            total_enrollments=0,
            completed_enrollments=0,
            in_progress_enrollments=0,
            completion_rate=0.0
        )
        db.add(stats)
        await db.commit()
        await db.refresh(stats)

    return stats


async def upsert_enrollment_stats(db: AsyncSession, target_date: date, **kwargs) -> EnrollmentStats:
    """
    Upsert enrollment stats for a specific date
    """
    stmt = insert(EnrollmentStats).values(date=target_date, **kwargs)
    stmt = stmt.on_conflict_do_update(
        index_elements=['date'],
        set_=kwargs
    )
    await db.execute(stmt)
    await db.commit()

    result = await db.execute(
        select(EnrollmentStats).where(EnrollmentStats.date == target_date)
    )
    return result.scalar_one()


async def upsert_course_popularity(
    db: AsyncSession,
    course_id: int,
    course_title: Optional[str] = None,
    **kwargs
) -> CoursePopularity:
    """
    Upsert course popularity
    """
    values = {"course_id": course_id, **kwargs}
    if course_title:
        values["course_title"] = course_title

    stmt = insert(CoursePopularity).values(**values)
    stmt = stmt.on_conflict_do_update(
        index_elements=['course_id'],
        set_=kwargs
    )
    await db.execute(stmt)
    await db.commit()

    result = await db.execute(
        select(CoursePopularity).where(CoursePopularity.course_id == course_id)
    )
    return result.scalar_one()


async def get_popular_courses(db: AsyncSession, limit: int = 10) -> List[CoursePopularity]:
    """
    Get most popular courses
    """
    result = await db.execute(
        select(CoursePopularity)
        .order_by(CoursePopularity.popularity_score.desc())
        .limit(limit)
    )
    return list(result.scalars().all())


async def upsert_ai_usage_stats(db: AsyncSession, target_date: date, **kwargs) -> AIUsageStats:
    """
    Upsert AI usage stats for a specific date
    """
    stmt = insert(AIUsageStats).values(date=target_date, **kwargs)
    stmt = stmt.on_conflict_do_update(
        index_elements=['date'],
        set_=kwargs
    )
    await db.execute(stmt)
    await db.commit()

    result = await db.execute(
        select(AIUsageStats).where(AIUsageStats.date == target_date)
    )
    return result.scalar_one()


async def get_enrollment_trends(
    db: AsyncSession,
    days: int = 30
) -> List[EnrollmentStats]:
    """
    Get enrollment trends over time
    """
    result = await db.execute(
        select(EnrollmentStats)
        .order_by(EnrollmentStats.date.desc())
        .limit(days)
    )
    return list(result.scalars().all())
