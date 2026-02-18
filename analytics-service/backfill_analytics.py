"""
Backfill Analytics Script

Populates analytics tables from existing database records.
Run this once to sync historical data into the Analytics Service.

Usage:
    docker exec smartcourse-analytics-service python backfill_analytics.py
"""
import asyncio
import os
from datetime import date
from sqlalchemy import select, func, text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# Import models from both services
import sys
sys.path.insert(0, '/app')

from app.core.database import Base
from app.models.metrics import (
    UserStats, CourseStats, EnrollmentStats,
    CompletionStats, CoursePopularity, AIUsageStats
)


async def backfill_user_stats(session: AsyncSession):
    """Backfill user statistics from users table"""
    print("📊 Backfilling user statistics...")

    # Count users by role
    result = await session.execute(text("""
        SELECT
            COUNT(*) FILTER (WHERE role = 'STUDENT') as total_students,
            COUNT(*) FILTER (WHERE role = 'INSTRUCTOR') as total_instructors,
            COUNT(*) FILTER (WHERE role = 'ADMIN') as total_admins
        FROM users
    """))
    row = result.fetchone()

    # Update or insert user stats
    await session.execute(text("""
        INSERT INTO user_stats (id, total_students, total_instructors, total_admins)
        VALUES (1, :students, :instructors, :admins)
        ON CONFLICT (id) DO UPDATE SET
            total_students = :students,
            total_instructors = :instructors,
            total_admins = :admins,
            last_updated = NOW()
    """), {
        'students': row[0] or 0,
        'instructors': row[1] or 0,
        'admins': row[2] or 0
    })

    print(f"✅ User stats: {row[0]} students, {row[1]} instructors, {row[2]} admins")


async def backfill_course_stats(session: AsyncSession):
    """Backfill course statistics from courses table"""
    print("📚 Backfilling course statistics...")

    result = await session.execute(text("""
        SELECT
            COUNT(*) as total_courses,
            COUNT(*) FILTER (WHERE status = 'READY') as published_courses,
            COUNT(*) FILTER (WHERE status = 'DRAFT') as draft_courses
        FROM courses
    """))
    row = result.fetchone()

    await session.execute(text("""
        INSERT INTO course_stats (id, total_courses, total_published_courses, total_draft_courses)
        VALUES (1, :total, :published, :draft)
        ON CONFLICT (id) DO UPDATE SET
            total_courses = :total,
            total_published_courses = :published,
            total_draft_courses = :draft,
            last_updated = NOW()
    """), {
        'total': row[0] or 0,
        'published': row[1] or 0,
        'draft': row[2] or 0
    })

    print(f"✅ Course stats: {row[0]} total, {row[1]} published, {row[2]} drafts")


async def backfill_enrollment_stats(session: AsyncSession):
    """Backfill enrollment time-series from enrollments table"""
    print("📈 Backfilling enrollment statistics...")

    # Get enrollments grouped by date
    result = await session.execute(text("""
        SELECT
            DATE(enrolled_at) as enrollment_date,
            COUNT(*) as new_enrollments,
            COUNT(*) FILTER (WHERE status = 'IN_PROGRESS') as active_enrollments,
            COUNT(*) FILTER (WHERE status = 'COMPLETED') as completed_enrollments
        FROM enrollments
        GROUP BY DATE(enrolled_at)
        ORDER BY enrollment_date
    """))

    rows = result.fetchall()
    total_enrollments = 0

    for row in rows:
        total_enrollments += row[1]  # Accumulate total

        await session.execute(text("""
            INSERT INTO enrollment_stats
            (date, new_enrollments, total_enrollments, active_enrollments, completed_enrollments)
            VALUES (:date, :new, :total, :active, :completed)
            ON CONFLICT (date) DO UPDATE SET
                new_enrollments = :new,
                total_enrollments = :total,
                active_enrollments = :active,
                completed_enrollments = :completed,
                updated_at = NOW()
        """), {
            'date': row[0],
            'new': row[1],
            'total': total_enrollments,
            'active': row[2],
            'completed': row[3]
        })

    print(f"✅ Enrollment stats: {len(rows)} days backfilled, {total_enrollments} total enrollments")


async def backfill_completion_stats(session: AsyncSession):
    """Backfill completion statistics"""
    print("🎯 Backfilling completion statistics...")

    result = await session.execute(text("""
        SELECT
            COUNT(*) as total_enrollments,
            COUNT(*) FILTER (WHERE status = 'COMPLETED') as completed_enrollments,
            COUNT(*) FILTER (WHERE status = 'IN_PROGRESS') as in_progress_enrollments
        FROM enrollments
    """))
    row = result.fetchone()

    total = row[0] or 0
    completed = row[1] or 0
    in_progress = row[2] or 0
    completion_rate = (completed * 100.0 / total) if total > 0 else 0.0

    await session.execute(text("""
        INSERT INTO completion_stats
        (id, total_enrollments, completed_enrollments, in_progress_enrollments, completion_rate)
        VALUES (1, :total, :completed, :in_progress, :rate)
        ON CONFLICT (id) DO UPDATE SET
            total_enrollments = :total,
            completed_enrollments = :completed,
            in_progress_enrollments = :in_progress,
            completion_rate = :rate,
            last_updated = NOW()
    """), {
        'total': total,
        'completed': completed,
        'in_progress': in_progress,
        'rate': completion_rate
    })

    print(f"✅ Completion stats: {completed}/{total} ({completion_rate:.1f}% completion rate)")


async def backfill_course_popularity(session: AsyncSession):
    """Backfill course popularity from enrollments"""
    print("⭐ Backfilling course popularity...")

    result = await session.execute(text("""
        SELECT
            c.id as course_id,
            c.title as course_title,
            COUNT(e.id) as enrollment_count,
            COUNT(*) FILTER (WHERE e.status = 'COMPLETED') as completion_count
        FROM courses c
        LEFT JOIN enrollments e ON c.id = e.course_id
        WHERE c.status = 'READY'
        GROUP BY c.id, c.title
        HAVING COUNT(e.id) > 0
        ORDER BY enrollment_count DESC
    """))

    rows = result.fetchall()

    for row in rows:
        enrollment_count = row[2]
        completion_count = row[3]
        completion_rate = (completion_count * 100.0 / enrollment_count) if enrollment_count > 0 else 0.0
        popularity_score = enrollment_count * 1.0 + completion_count * 2.0  # Weighted score

        await session.execute(text("""
            INSERT INTO course_popularity
            (course_id, course_title, enrollment_count, completion_count, completion_rate, popularity_score)
            VALUES (:course_id, :title, :enrollments, :completions, :rate, :score)
            ON CONFLICT (course_id) DO UPDATE SET
                course_title = :title,
                enrollment_count = :enrollments,
                completion_count = :completions,
                completion_rate = :rate,
                popularity_score = :score,
                last_updated = NOW()
        """), {
            'course_id': row[0],
            'title': row[1],
            'enrollments': enrollment_count,
            'completions': completion_count,
            'rate': completion_rate,
            'score': popularity_score
        })

    print(f"✅ Course popularity: {len(rows)} courses backfilled")


async def main():
    """Main backfill execution"""
    database_url = os.getenv('DATABASE_URL', 'postgresql+asyncpg://postgres:secret@postgres:5432/smartcourse')

    print("🚀 Starting Analytics Backfill...")
    print(f"📍 Database: {database_url.split('@')[1]}")
    print()

    # Create async engine
    engine = create_async_engine(database_url, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        try:
            # Run all backfill operations
            await backfill_user_stats(session)
            await backfill_course_stats(session)
            await backfill_enrollment_stats(session)
            await backfill_completion_stats(session)
            await backfill_course_popularity(session)

            # Commit all changes
            await session.commit()

            print()
            print("✅ Backfill completed successfully!")
            print()
            print("📊 Verify with:")
            print("   curl http://localhost:8003/analytics/overview | jq")

        except Exception as e:
            await session.rollback()
            print(f"❌ Backfill failed: {e}")
            raise
        finally:
            await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
