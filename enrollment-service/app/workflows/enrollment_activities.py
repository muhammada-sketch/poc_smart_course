"""
Enrollment Processing Activities - Temporal Activity Definitions

Activities encapsulate ALL I/O operations (database queries, Kafka, external APIs).
All activities MUST be idempotent (safe to retry).
"""
from temporalio import activity
from dataclasses import dataclass
from typing import Optional, List, Dict, Any
import logging
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select, insert
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.models.enrollment import Enrollment, EnrollmentStatus
from app.models.progress import Progress
from app.core.config import get_settings
from app.services.events import emit_enrollment_created

logger = logging.getLogger(__name__)
settings = get_settings()

# Create async engine for activities (separate from main app)
engine = create_async_engine(settings.database_url, echo=False)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


@dataclass
class EnrollmentValidation:
    """Result of enrollment validation"""
    is_valid: bool
    message: str
    enrollment_data: Optional[Dict[str, Any]] = None


@activity.defn
async def validate_enrollment(enrollment_id: int) -> EnrollmentValidation:
    """
    Validate that enrollment exists
    Idempotent: Always returns same result for same enrollment
    """
    activity.logger.info(f"Validating enrollment_id={enrollment_id}")

    async with AsyncSessionLocal() as db:
        try:
            result = await db.execute(
                select(Enrollment).where(Enrollment.id == enrollment_id)
            )
            enrollment = result.scalar_one_or_none()

            if not enrollment:
                return EnrollmentValidation(
                    is_valid=False,
                    message=f"Enrollment {enrollment_id} not found"
                )

            activity.logger.info(
                f"Enrollment {enrollment_id} validated: "
                f"user_id={enrollment.user_id}, course_id={enrollment.course_id}"
            )

            return EnrollmentValidation(
                is_valid=True,
                message="Enrollment is valid",
                enrollment_data={
                    "enrollment_id": enrollment.id,
                    "user_id": enrollment.user_id,
                    "course_id": enrollment.course_id,
                    "status": enrollment.status.value,
                    "enrolled_at": enrollment.enrolled_at.isoformat()
                }
            )

        except Exception as e:
            activity.logger.error(f"Error validating enrollment: {e}")
            raise


@activity.defn
async def check_prerequisites(user_id: int, course_id: int) -> bool:
    """
    Check if user meets course prerequisites (placeholder)
    Idempotent: Always returns same result for same inputs
    Week 3+ will implement actual prerequisite checking
    """
    activity.logger.info(
        f"Checking prerequisites for user_id={user_id}, course_id={course_id} (placeholder)"
    )

    # Placeholder - always returns True
    # Week 3+ will check if user has completed required prerequisite courses
    return True


@activity.defn
async def check_capacity(course_id: int) -> bool:
    """
    Check if course has capacity for new enrollments (placeholder)
    Idempotent: A
    """
    activity.logger.info(f"Checking capacity for course_id={course_id} (placeholder)")

    # Placeholder - always returns True
    # Future implementation will check enrollment limits
    return True


@activity.defn
async def initialize_progress(enrollment_id: int, course_id: int) -> Dict[str, Any]:
    """
    Initialize progress records for all lessons in the course
    Idempotent: Uses UPSERT to handle duplicate calls safely

    NOTE: This is a placeholder implementation. In a real system with separate databases,
    we would need to call the Course Service API to get the list of lessons.
    For now, we'll create a placeholder implementation that will be updated in Phase 2.
    """
    activity.logger.info(
        f"Initializing progress for enrollment_id={enrollment_id}, course_id={course_id}"
    )

    async with AsyncSessionLocal() as db:
        try:
            # TODO Phase 2: Call Course Service API to get lessons
            # For now, this is a placeholder that assumes we can access course data
            # In Phase 2 with database-per-service, we'll need to:
            # 1. Make HTTP request to Course Service API
            # 2. Get list of lesson IDs for the course
            # 3. Create progress records for each lesson

            # Placeholder: Create a single progress record to demonstrate the pattern
            # Real implementation will iterate over all lessons from Course Service API
            activity.logger.info(
                f"Progress initialization placeholder for enrollment {enrollment_id}. "
                "Phase 2 will implement full lesson fetching via Course Service API."
            )

            # For now, check if any progress records exist
            result = await db.execute(
                select(Progress).where(Progress.enrollment_id == enrollment_id)
            )
            existing_progress = list(result.scalars().all())

            if existing_progress:
                activity.logger.info(
                    f"Progress already initialized: {len(existing_progress)} records found"
                )
                return {
                    "enrollment_id": enrollment_id,
                    "progress_count": len(existing_progress),
                    "initialized": True
                }

            # If no progress exists, we'll create placeholder records
            # This will be replaced with actual lesson fetching in Phase 2
            activity.logger.info("No existing progress found. Placeholder initialization.")

            return {
                "enrollment_id": enrollment_id,
                "progress_count": 0,
                "initialized": True,
                "note": "Placeholder - Phase 2 will fetch lessons from Course Service API"
            }

        except Exception as e:
            activity.logger.error(f"Error initializing progress: {e}")
            raise


@activity.defn
async def emit_enrollment_event(
    enrollment_id: int,
    user_id: int,
    course_id: int,
    enrolled_at: str
) -> bool:
    """
    Emit enrollment.created event to Kafka
    Idempotent: Event has unique event_id, duplicates handled by consumers
    """
    activity.logger.info(f"Emitting enrollment.created event for enrollment_id={enrollment_id}")

    try:
        await emit_enrollment_created(
            enrollment_id=enrollment_id,
            user_id=user_id,
            course_id=course_id,
            enrolled_at=datetime.fromisoformat(enrolled_at)
        )
        activity.logger.info(f"Successfully emitted event for enrollment {enrollment_id}")
        return True
    except Exception as e:
        activity.logger.error(f"Error emitting enrollment event: {e}")
        # Don't raise - event emission failure shouldn't block workflow
        return False


@activity.defn
async def send_notification(user_id: int, course_id: int, enrollment_id: int) -> bool:
    """
    Send enrollment confirmation notification (placeholder)
    Idempotent: Can be called multiple times safely
    """
    activity.logger.info(
        f"Sending notification for enrollment_id={enrollment_id}, "
        f"user_id={user_id}, course_id={course_id} (placeholder)"
    )

    # Placeholder - Week 3+ will implement actual notifications
    # (Email, push notifications, etc.)
    return True


@activity.defn
async def compensate_enrollment_status(enrollment_id: int) -> bool:
    """
    Compensation: Mark enrollment as FAILED
    Idempotent: Can be called multiple times
    """
    activity.logger.info(f"Compensating enrollment {enrollment_id} - marking as failed")

    async with AsyncSessionLocal() as db:
        try:
            result = await db.execute(
                select(Enrollment).where(Enrollment.id == enrollment_id)
            )
            enrollment = result.scalar_one_or_none()

            if not enrollment:
                activity.logger.warning(
                    f"Enrollment {enrollment_id} not found during compensation"
                )
                return False

            # Note: We don't have a FAILED status in the enum, so we'll keep it as ENROLLED
            # but clear the workflow_id to indicate failure
            enrollment.workflow_id = None

            await db.commit()

            activity.logger.info(f"Successfully compensated enrollment {enrollment_id}")
            return True

        except Exception as e:
            activity.logger.error(f"Error during enrollment compensation: {e}")
            return False


@activity.defn
async def compensate_progress(enrollment_id: int) -> bool:
    """
    Compensation: Delete progress records created during workflow
    Idempotent: Can be called multiple times
    """
    activity.logger.info(f"Compensating progress for enrollment {enrollment_id}")

    async with AsyncSessionLocal() as db:
        try:
            # Delete all progress records for this enrollment
            result = await db.execute(
                select(Progress).where(Progress.enrollment_id == enrollment_id)
            )
            progress_records = list(result.scalars().all())

            for progress in progress_records:
                await db.delete(progress)

            await db.commit()

            activity.logger.info(
                f"Successfully compensated progress: deleted {len(progress_records)} records"
            )
            return True

        except Exception as e:
            activity.logger.error(f"Error during progress compensation: {e}")
            return False
