"""
Enrollment API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.core.database import get_db
from app.dependencies import get_current_student, get_current_user
from app.schemas.enrollment import (
    EnrollmentCreate,
    EnrollmentOut,
    EnrollmentWithProgress,
    EnrollmentComplete
)
from app.schemas.progress import ProgressUpdate, ProgressOut
from app.crud import enrollment as enrollment_crud
from app.crud import progress as progress_crud
from app.models.enrollment import EnrollmentStatus
from app.services.enrollment import start_enrollment_workflow
from app.services.events import emit_enrollment_created, emit_progress_updated
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/enrollments", tags=["enrollments"])


@router.post("/", response_model=EnrollmentOut, status_code=status.HTTP_201_CREATED)
async def create_enrollment(
    enrollment_data: EnrollmentCreate,
    current_user: dict = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
):
    """
    Enroll student into a course (idempotent - returns existing enrollment if duplicate)
    """
    user_id = current_user["user_id"]
    course_id = enrollment_data.course_id

    existing_enrollment = await enrollment_crud.get_enrollment_by_user_and_course(
        db, user_id, course_id
    )

    if existing_enrollment:
        logger.info(
            f"User {user_id} already enrolled in course {course_id}, "
            f"returning existing enrollment"
        )
        return existing_enrollment

    # TODO: In production, validate course exists and check prerequisites via Course Service

    enrollment = await enrollment_crud.create_enrollment(
        db=db,
        enrollment_data=enrollment_data,
        user_id=user_id
    )

    try:
        workflow_id = await start_enrollment_workflow(
            enrollment_id=enrollment.id,
            user_id=user_id,
            course_id=course_id
        )

        enrollment = await enrollment_crud.update_enrollment_status(
            db=db,
            enrollment=enrollment,
            status=EnrollmentStatus.ENROLLED,
            workflow_id=workflow_id
        )

    except Exception as e:
        logger.warning(f"Failed to start workflow for enrollment {enrollment.id}: {e}")
        # Continue even if workflow fails - enrollment is recorded

    await emit_enrollment_created(
        enrollment_id=enrollment.id,
        user_id=user_id,
        course_id=course_id,
        enrolled_at=enrollment.enrolled_at
    )

    logger.info(f"User {user_id} enrolled in course {course_id}, enrollment_id={enrollment.id}")

    return enrollment


@router.get("/my", response_model=List[EnrollmentOut])
async def list_my_enrollments(
    skip: int = 0,
    limit: int = 100,
    current_user: dict = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
):
    """
    List current user's enrollments
    """
    user_id = current_user["user_id"]
    enrollments = await enrollment_crud.get_user_enrollments(
        db=db,
        user_id=user_id,
        skip=skip,
        limit=limit
    )
    return enrollments


@router.get("/{enrollment_id}", response_model=EnrollmentWithProgress)
async def get_enrollment_with_progress(
    enrollment_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get enrollment with progress details and completion percentage
    """
    enrollment = await enrollment_crud.get_enrollment_by_id(db, enrollment_id)

    if not enrollment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Enrollment not found"
        )

    if current_user["role"] not in ["admin", "instructor"]:
        if enrollment.user_id != current_user["user_id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only view your own enrollments"
            )

    progress_records = await progress_crud.get_enrollment_progress(db, enrollment_id)
    total_lessons = len(progress_records)
    completed_lessons = sum(1 for p in progress_records if p.completed)
    completion_percentage = (
        (completed_lessons / total_lessons * 100) if total_lessons > 0 else 0.0
    )

    return EnrollmentWithProgress(
        enrollment=EnrollmentOut.model_validate(enrollment),
        progress=[
            {
                "lesson_id": p.lesson_id,
                "completed": p.completed,
                "completed_at": p.completed_at
            }
            for p in progress_records
        ],
        total_lessons=total_lessons,
        completed_lessons=completed_lessons,
        completion_percentage=round(completion_percentage, 2)
    )


@router.patch("/{enrollment_id}/progress/{lesson_id}", response_model=ProgressOut)
async def update_lesson_progress(
    enrollment_id: int,
    lesson_id: int,
    progress_data: ProgressUpdate,
    current_user: dict = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
):
    """
    Mark lesson as complete
    """
    user_id = current_user["user_id"]

    enrollment = await enrollment_crud.get_enrollment_by_id(db, enrollment_id)
    if not enrollment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Enrollment not found"
        )

    if enrollment.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own progress"
        )

    progress = await progress_crud.get_progress_by_enrollment_and_lesson(
        db, enrollment_id, lesson_id
    )

    if not progress:
        progress = await progress_crud.create_progress_record(
            db, enrollment_id, lesson_id
        )

    if progress_data.completed and not progress.completed:
        progress = await progress_crud.mark_lesson_complete(db, progress)

        if enrollment.status == EnrollmentStatus.ENROLLED:
            await enrollment_crud.update_enrollment_status(
                db=db,
                enrollment=enrollment,
                status=EnrollmentStatus.IN_PROGRESS
            )

        await emit_progress_updated(
            enrollment_id=enrollment_id,
            user_id=user_id,
            lesson_id=lesson_id,
            completed=True,
            completed_at=progress.completed_at
        )

        logger.info(
            f"User {user_id} completed lesson {lesson_id} "
            f"in enrollment {enrollment_id}"
        )

    return progress


@router.post("/{enrollment_id}/complete", response_model=EnrollmentComplete)
async def complete_enrollment(
    enrollment_id: int,
    current_user: dict = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
):
    """
    Mark enrollment as completed
    """
    user_id = current_user["user_id"]

    # Verify enrollment ownership
    enrollment = await enrollment_crud.get_enrollment_by_id(db, enrollment_id)
    if not enrollment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Enrollment not found"
        )

    if enrollment.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only complete your own enrollments"
        )

    if enrollment.status == EnrollmentStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Enrollment is already completed"
        )

    enrollment = await enrollment_crud.update_enrollment_status(
        db=db,
        enrollment=enrollment,
        status=EnrollmentStatus.COMPLETED
    )

    await emit_enrollment_created(
        enrollment_id=enrollment.id,
        user_id=user_id,
        course_id=enrollment.course_id,
        enrolled_at=enrollment.completed_at
    )

    logger.info(f"User {user_id} completed enrollment {enrollment_id}")

    return EnrollmentComplete(
        message="Enrollment completed successfully",
        enrollment_id=enrollment.id,
        status=enrollment.status,
        completed_at=enrollment.completed_at
    )
