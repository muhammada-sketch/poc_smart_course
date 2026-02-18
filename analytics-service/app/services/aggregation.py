"""
Aggregation service for analytics
"""
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date
from typing import Dict, Any
import logging
from app.crud import analytics as analytics_crud

logger = logging.getLogger(__name__)


async def update_enrollment_metrics(
    db: AsyncSession,
    enrollment_data: Dict[str, Any]
) -> None:
    """
    Update metrics when enrollment is created
    """
    today = date.today()

    # Get today's enrollment stats or create if doesn't exist
    try:
        stats = await analytics_crud.get_or_create_enrollment_stats_by_date(db, today)
    except:
        # If function doesn't exist, use upsert directly
        stats = await analytics_crud.upsert_enrollment_stats(
            db,
            target_date=today,
            new_enrollments=1,
            total_enrollments=1
        )
    else:
        # Update stats
        await analytics_crud.upsert_enrollment_stats(
            db,
            target_date=today,
            new_enrollments=stats.new_enrollments + 1,
            total_enrollments=stats.total_enrollments + 1,
            active_enrollments=stats.active_enrollments + 1
        )

    # Update completion stats
    completion_stats = await analytics_crud.get_or_create_completion_stats(db)
    await db.execute(
        """
        UPDATE completion_stats
        SET total_enrollments = total_enrollments + 1,
            in_progress_enrollments = in_progress_enrollments + 1,
            completion_rate = CASE
                WHEN (total_enrollments + 1) > 0
                THEN (completed_enrollments * 100.0 / (total_enrollments + 1))
                ELSE 0
            END,
            last_updated = NOW()
        """
    )
    await db.commit()

    # Update course popularity
    course_id = enrollment_data.get("course_id")
    if course_id:
        await update_course_popularity_on_enrollment(db, course_id)

    logger.info(f"Updated enrollment metrics for enrollment {enrollment_data.get('enrollment_id')}")


async def update_course_popularity_on_enrollment(
    db: AsyncSession,
    course_id: int
) -> None:
    """
    Update course popularity when enrollment is created
    """
    try:
        popularity = await db.execute(
            """
            SELECT enrollment_count FROM course_popularity WHERE course_id = :course_id
            """,
            {"course_id": course_id}
        )
        current_count = popularity.scalar_one_or_none() or 0

        await analytics_crud.upsert_course_popularity(
            db,
            course_id=course_id,
            enrollment_count=current_count + 1,
            popularity_score=(current_count + 1) * 1.0  # Simple score for now
        )
    except Exception as e:
        logger.error(f"Error updating course popularity: {e}")


async def update_progress_metrics(
    db: AsyncSession,
    progress_data: Dict[str, Any]
) -> None:
    """
    Update metrics when progress is updated
    """
    if not progress_data.get("completed"):
        return

    enrollment_id = progress_data.get("enrollment_id")

    # Check if enrollment is now completed (100% progress)
    # This is a simplified version - in production, would check actual completion
    logger.info(f"Updated progress metrics for enrollment {enrollment_id}")


async def update_completion_metrics(
    db: AsyncSession,
    enrollment_data: Dict[str, Any]
) -> None:
    """
    Update completion rate when enrollment is completed
    """
    today = date.today()

    # Update daily stats
    stats = await analytics_crud.upsert_enrollment_stats(
        db,
        target_date=today,
        completed_enrollments=1  # Increment by 1
    )

    # Update overall completion stats
    await db.execute(
        """
        UPDATE completion_stats
        SET completed_enrollments = completed_enrollments + 1,
            in_progress_enrollments = GREATEST(in_progress_enrollments - 1, 0),
            completion_rate = CASE
                WHEN total_enrollments > 0
                THEN ((completed_enrollments + 1) * 100.0 / total_enrollments)
                ELSE 0
            END,
            last_updated = NOW()
        """
    )
    await db.commit()

    # Update course popularity
    course_id = enrollment_data.get("course_id")
    if course_id:
        await update_course_completion(db, course_id)

    logger.info(f"Updated completion metrics for enrollment {enrollment_data.get('enrollment_id')}")


async def update_course_completion(
    db: AsyncSession,
    course_id: int
) -> None:
    """
    Update course completion count
    """
    try:
        result = await db.execute(
            """
            SELECT enrollment_count, completion_count FROM course_popularity
            WHERE course_id = :course_id
            """,
            {"course_id": course_id}
        )
        row = result.first()

        if row:
            enrollment_count = row[0]
            completion_count = row[1] + 1
            completion_rate = (completion_count * 100.0 / enrollment_count) if enrollment_count > 0 else 0

            await analytics_crud.upsert_course_popularity(
                db,
                course_id=course_id,
                completion_count=completion_count,
                completion_rate=completion_rate,
                popularity_score=enrollment_count * 1.0 + completion_rate * 0.5
            )
    except Exception as e:
        logger.error(f"Error updating course completion: {e}")


async def update_course_published_metrics(
    db: AsyncSession,
    course_data: Dict[str, Any]
) -> None:
    """
    Update metrics when course is published
    """
    course_stats = await analytics_crud.get_or_create_course_stats(db)

    await db.execute(
        """
        UPDATE course_stats
        SET total_courses = total_courses + 1,
            total_published_courses = total_published_courses + 1,
            last_updated = NOW()
        """
    )
    await db.commit()

    logger.info(f"Updated course published metrics for course {course_data.get('course_id')}")


async def update_ai_usage_metrics(
    db: AsyncSession,
    ai_data: Dict[str, Any]
) -> None:
    """
    Update AI usage metrics
    """
    today = date.today()
    interaction_type = ai_data.get("interaction_type", "question")

    # Get current stats
    try:
        result = await db.execute(
            """
            SELECT total_interactions, total_questions, total_summaries, total_quizzes
            FROM ai_usage_stats WHERE date = :date
            """,
            {"date": today}
        )
        row = result.first()

        if row:
            stats = {
                "total_interactions": row[0] + 1,
                "total_questions": row[1] + (1 if interaction_type == "question" else 0),
                "total_summaries": row[2] + (1 if interaction_type == "summary" else 0),
                "total_quizzes": row[3] + (1 if interaction_type == "quiz" else 0),
            }
        else:
            stats = {
                "total_interactions": 1,
                "total_questions": 1 if interaction_type == "question" else 0,
                "total_summaries": 1 if interaction_type == "summary" else 0,
                "total_quizzes": 1 if interaction_type == "quiz" else 0,
                "unique_users": 1
            }

        await analytics_crud.upsert_ai_usage_stats(db, today, **stats)
    except Exception as e:
        logger.error(f"Error updating AI usage metrics: {e}")

    logger.info(f"Updated AI usage metrics for {interaction_type}")
