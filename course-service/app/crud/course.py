"""
CRUD operations for Course model
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from app.models.course import Course, CourseStatus
from app.schemas.course import CourseCreate, CourseUpdate


async def create_course(db: AsyncSession, course_data: CourseCreate, instructor_id: int) -> Course:
    """Create a new course"""
    course = Course(
        **course_data.model_dump(),
        instructor_id=instructor_id,
        status=CourseStatus.DRAFT
    )
    db.add(course)
    await db.commit()
    await db.refresh(course)
    return course


async def get_course_by_id(db: AsyncSession, course_id: int) -> Optional[Course]:
    """Get course by ID"""
    result = await db.execute(
        select(Course).where(Course.id == course_id)
    )
    return result.scalar_one_or_none()


async def get_courses(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100,
    instructor_id: Optional[int] = None
) -> List[Course]:
    """Get all courses with optional filtering"""
    query = select(Course)

    if instructor_id:
        query = query.where(Course.instructor_id == instructor_id)

    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return list(result.scalars().all())


async def update_course(
    db: AsyncSession,
    course: Course,
    course_data: CourseUpdate
) -> Course:
    """Update course fields"""
    update_data = course_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(course, field, value)

    await db.commit()
    await db.refresh(course)
    return course


async def update_course_status(
    db: AsyncSession,
    course: Course,
    status: CourseStatus,
    workflow_id: Optional[str] = None
) -> Course:
    """Update course status and workflow ID"""
    course.status = status
    if workflow_id:
        course.workflow_id = workflow_id

    await db.commit()
    await db.refresh(course)
    return course


async def delete_course(db: AsyncSession, course: Course) -> None:
    """Delete a course"""
    await db.delete(course)
    await db.commit()
