"""
Course Publishing Activities - Temporal Activity Definitions

Activities encapsulate ALL I/O operations (database queries, Kafka, cache).
All activities MUST be idempotent (safe to retry).
"""
from temporalio import activity
from dataclasses import dataclass
from typing import Optional, List, Dict, Any
import logging
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select

from app.models.course import Course, CourseStatus
from app.models.module import Module
from app.models.lesson import Lesson
from app.core.config import get_settings
from app.services.events import emit_course_published
from app.core.cache import delete_cached, set_cached, course_cache_key
from app.core.kafka import get_kafka_producer

logger = logging.getLogger(__name__)
settings = get_settings()

# Create async engine for activities (separate from main app)
engine = create_async_engine(settings.database_url, echo=False)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


@dataclass
class ValidationResult:
    """Result of course content validation"""
    is_valid: bool
    message: str
    module_count: int = 0
    lesson_count: int = 0


@dataclass
class ChunkResult:
    """Result of content chunking (placeholder for Week 3)"""
    chunk_count: int
    chunks: List[str]


@dataclass
class EmbeddingResult:
    """Result of embedding generation (placeholder for Week 3)"""
    embedding_count: int
    success: bool


@activity.defn
async def validate_course_content(course_id: int) -> ValidationResult:
    """
    Validate that course has modules and lessons
    Idempotent: Always returns same result for same course state
    """
    activity.logger.info(f"Validating course content for course_id={course_id}")

    async with AsyncSessionLocal() as db:
        try:
            # Get course with modules
            result = await db.execute(
                select(Course).where(Course.id == course_id)
            )
            course = result.scalar_one_or_none()

            if not course:
                return ValidationResult(
                    is_valid=False,
                    message=f"Course {course_id} not found"
                )

            # Get modules
            module_result = await db.execute(
                select(Module).where(Module.course_id == course_id)
            )
            modules = list(module_result.scalars().all())

            if not modules:
                return ValidationResult(
                    is_valid=False,
                    message="Course has no modules",
                    module_count=0,
                    lesson_count=0
                )

            # Get lessons count
            lesson_result = await db.execute(
                select(Lesson).join(Module).where(Module.course_id == course_id)
            )
            lessons = list(lesson_result.scalars().all())

            if not lessons:
                return ValidationResult(
                    is_valid=False,
                    message="Course has no lessons",
                    module_count=len(modules),
                    lesson_count=0
                )

            activity.logger.info(
                f"Course {course_id} validation passed: "
                f"{len(modules)} modules, {len(lessons)} lessons"
            )

            return ValidationResult(
                is_valid=True,
                message="Course content is valid",
                module_count=len(modules),
                lesson_count=len(lessons)
            )

        except Exception as e:
            activity.logger.error(f"Error validating course content: {e}")
            raise


@activity.defn
async def update_course_status(
    course_id: int,
    status: str,
    workflow_id: Optional[str] = None,
    published_at: Optional[str] = None
) -> Dict[str, Any]:
    """
    Update course status in database
    Idempotent: Can be called multiple times with same status
    """
    activity.logger.info(
        f"Updating course {course_id} status to {status}, workflow_id={workflow_id}"
    )

    async with AsyncSessionLocal() as db:
        try:
            # Get course
            result = await db.execute(
                select(Course).where(Course.id == course_id)
            )
            course = result.scalar_one_or_none()

            if not course:
                raise ValueError(f"Course {course_id} not found")

            # Update status
            course.status = CourseStatus(status)
            if workflow_id:
                course.workflow_id = workflow_id
            if published_at:
                course.published_at = datetime.fromisoformat(published_at)

            await db.commit()
            await db.refresh(course)

            activity.logger.info(f"Successfully updated course {course_id} to {status}")

            # Write-Through: Update cache after database update
            cache_key = course_cache_key(course_id)
            course_dict = {
                "course_id": course.id,
                "status": course.status.value,
                "workflow_id": course.workflow_id,
                "title": course.title,
                "instructor_id": course.instructor_id,
                "description": course.description,
                "tags": course.tags,
                "difficulty": course.difficulty.value,
                "category": course.category,
                "created_at": course.created_at.isoformat(),
                "updated_at": course.updated_at.isoformat() if course.updated_at else None,
                "published_at": course.published_at.isoformat() if course.published_at else None
            }
            await set_cached(cache_key, course_dict)
            activity.logger.info(f"Updated cache for course {course_id}")

            return {
                "course_id": course.id,
                "status": course.status.value,
                "workflow_id": course.workflow_id,
                "title": course.title,
                "instructor_id": course.instructor_id,
                "published_at": course.published_at.isoformat() if course.published_at else None
            }

        except Exception as e:
            activity.logger.error(f"Error updating course status: {e}")
            raise


@activity.defn
async def chunk_course_content(course_id: int) -> ChunkResult:
    """
    Chunk course content for RAG (placeholder for Week 3)
    Idempotent: Always returns same chunks for same content
    """
    activity.logger.info(f"Chunking course content for course_id={course_id} (placeholder)")

    # Placeholder implementation - Week 3 will implement actual chunking
    # For now, just return a mock result
    return ChunkResult(
        chunk_count=0,
        chunks=[]
    )


@activity.defn
async def generate_embeddings(chunks: List[str]) -> EmbeddingResult:
    """
    Generate embeddings for content chunks (placeholder for Week 3)
    Idempotent: Same chunks produce same embeddings
    """
    activity.logger.info(f"Generating embeddings for {len(chunks)} chunks (placeholder)")

    # Placeholder implementation - Week 3 will implement actual embedding generation
    return EmbeddingResult(
        embedding_count=0,
        success=True
    )


@activity.defn
async def publish_course_event(
    course_id: int,
    instructor_id: int,
    title: str,
    status: str,
    published_at: str
) -> bool:
    """
    Publish course.published event to Kafka
    Idempotent: Event has unique event_id, duplicates are handled by consumers
    """
    activity.logger.info(f"Publishing course.published event for course_id={course_id}")

    try:
        await emit_course_published(
            course_id=course_id,
            instructor_id=instructor_id,
            title=title,
            status=status,
            published_at=datetime.fromisoformat(published_at)
        )
        activity.logger.info(f"Successfully published event for course {course_id}")
        return True
    except Exception as e:
        activity.logger.error(f"Error publishing course event: {e}")
        # Don't raise - event emission failure shouldn't block workflow
        return False


@activity.defn
async def update_cache(course_id: int) -> bool:
    """
    Update Redis cache with latest course data (Write-Through)
    Idempotent: Writing same data multiple times is safe
    """
    activity.logger.info(f"Updating cache for course_id={course_id} (write-through)")

    async with AsyncSessionLocal() as db:
        try:
            # Get latest course data from database
            result = await db.execute(
                select(Course).where(Course.id == course_id)
            )
            course = result.scalar_one_or_none()

            if not course:
                activity.logger.warning(f"Course {course_id} not found, cannot update cache")
                return False

            # Write-Through: Update cache with latest data
            cache_key = course_cache_key(course_id)
            course_dict = {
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
            success = await set_cached(cache_key, course_dict)

            if success:
                activity.logger.info(f"Successfully updated cache for course {course_id}")
            else:
                activity.logger.warning(f"Cache update may have failed for course {course_id}")

            return success
        except Exception as e:
            activity.logger.error(f"Error updating cache: {e}")
            # Don't raise - cache failure shouldn't block workflow
            return False


@activity.defn
async def compensate_course_status(course_id: int, previous_status: str) -> bool:
    """
    Compensation: Rollback course status to previous value
    Idempotent: Can be called multiple times
    """
    activity.logger.info(
        f"Compensating course {course_id} - rolling back to status {previous_status}"
    )

    async with AsyncSessionLocal() as db:
        try:
            result = await db.execute(
                select(Course).where(Course.id == course_id)
            )
            course = result.scalar_one_or_none()

            if not course:
                activity.logger.warning(f"Course {course_id} not found during compensation")
                return False

            course.status = CourseStatus(previous_status)
            course.workflow_id = None

            await db.commit()

            activity.logger.info(
                f"Successfully compensated course {course_id} to {previous_status}"
            )
            return True

        except Exception as e:
            activity.logger.error(f"Error during compensation: {e}")
            return False


@activity.defn
async def compensate_cache(course_id: int) -> bool:
    """
    Compensation: Clear invalid cache entries
    Idempotent: Can be called multiple times
    """
    activity.logger.info(f"Compensating cache for course_id={course_id}")

    try:
        cache_key = course_cache_key(course_id)
        await delete_cached(cache_key)
        activity.logger.info(f"Successfully compensated cache for course {course_id}")
        return True
    except Exception as e:
        activity.logger.error(f"Error during cache compensation: {e}")
        return False
