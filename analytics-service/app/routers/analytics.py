"""
Analytics API endpoints
Note: These are minimal query endpoints - service is primarily event-driven
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.core.database import get_db
from app.schemas.analytics import (
    UserStatsOut,
    CourseStatsOut,
    EnrollmentStatsOut,
    CompletionStatsOut,
    CoursePopularityOut,
    AIUsageStatsOut,
    OverviewStats
)
from app.crud import analytics as analytics_crud

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/overview", response_model=OverviewStats)
async def get_overview(db: AsyncSession = Depends(get_db)):
    """
    Get overview of all metrics
    """
    user_stats = await analytics_crud.get_or_create_user_stats(db)
    course_stats = await analytics_crud.get_or_create_course_stats(db)
    completion_stats = await analytics_crud.get_or_create_completion_stats(db)
    popular_courses = await analytics_crud.get_popular_courses(db, limit=5)

    return OverviewStats(
        user_stats=UserStatsOut.model_validate(user_stats),
        course_stats=CourseStatsOut.model_validate(course_stats),
        completion_stats=CompletionStatsOut.model_validate(completion_stats),
        popular_courses=[CoursePopularityOut.model_validate(c) for c in popular_courses]
    )


@router.get("/enrollments/trends", response_model=List[EnrollmentStatsOut])
async def get_enrollment_trends(
    days: int = 30,
    db: AsyncSession = Depends(get_db)
):
    """
    Get enrollment trends over time
    """
    trends = await analytics_crud.get_enrollment_trends(db, days=days)
    return [EnrollmentStatsOut.model_validate(t) for t in trends]


@router.get("/courses/popular", response_model=List[CoursePopularityOut])
async def get_popular_courses(
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    """
    Get most popular courses
    """
    courses = await analytics_crud.get_popular_courses(db, limit=limit)
    return [CoursePopularityOut.model_validate(c) for c in courses]


@router.get("/completion-rate", response_model=CompletionStatsOut)
async def get_completion_rate(db: AsyncSession = Depends(get_db)):
    """
    Get completion rate statistics
    """
    stats = await analytics_crud.get_or_create_completion_stats(db)
    return CompletionStatsOut.model_validate(stats)


@router.get("/users/stats", response_model=UserStatsOut)
async def get_user_stats(db: AsyncSession = Depends(get_db)):
    """
    Get user statistics
    """
    stats = await analytics_crud.get_or_create_user_stats(db)
    return UserStatsOut.model_validate(stats)


@router.get("/courses/stats", response_model=CourseStatsOut)
async def get_course_stats(db: AsyncSession = Depends(get_db)):
    """
    Get course statistics
    """
    stats = await analytics_crud.get_or_create_course_stats(db)
    return CourseStatsOut.model_validate(stats)
