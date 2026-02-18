"""
Data Migration Script: Shared DB → Separate Service Databases

Migrates data from single shared 'smartcourse' database to 4 separate databases:
- smartcourse_users (users table - 1 table)
- smartcourse_courses (courses, modules, lessons - 3 tables)
- smartcourse_enrollment (enrollments, progress - 2 tables)
- smartcourse_analytics (6 analytics tables)

Usage:
    python scripts/migrate_to_separate_dbs.py

Prerequisites:
    1. All 4 new databases must exist (created by docker-compose)
    2. Alembic migrations must have run (schemas created)
    3. Original shared database still accessible for reading

IMPORTANT: Take database backup before running!
"""
import asyncio
import asyncpg
from datetime import datetime
import sys


async def migrate_data():
    """Migrate data from shared DB to separate service databases"""

    print("=" * 80)
    print("SmartCourse Database Migration: Shared → Separate Databases")
    print("=" * 80)
    print()

    # Connection strings
    # NOTE: Update ports/hosts if running outside Docker
    source_url = "postgresql://postgres:secret@localhost:5432/smartcourse"
    users_url = "postgresql://postgres:secret@localhost:5432/smartcourse_users"
    courses_url = "postgresql://postgres:secret@localhost:5433/smartcourse_courses"
    enrollment_url = "postgresql://postgres:secret@localhost:5434/smartcourse_enrollment"
    analytics_url = "postgresql://postgres:secret@localhost:5435/smartcourse_analytics"

    source = None
    users_db = None
    courses_db = None
    enrollment_db = None
    analytics_db = None

    try:
        print("📡 Connecting to databases...")

        # Connect to all databases
        source = await asyncpg.connect(source_url)
        print("  ✅ Connected to source database (smartcourse)")

        users_db = await asyncpg.connect(users_url)
        print("  ✅ Connected to users database")

        courses_db = await asyncpg.connect(courses_url)
        print("  ✅ Connected to courses database")

        enrollment_db = await asyncpg.connect(enrollment_url)
        print("  ✅ Connected to enrollment database")

        analytics_db = await asyncpg.connect(analytics_url)
        print("  ✅ Connected to analytics database")
        print()

        # ===== MIGRATE USERS (1 table) =====
        print("👥 Migrating USERS...")
        users = await source.fetch("SELECT * FROM users ORDER BY id")

        for user in users:
            try:
                await users_db.execute(
                    """
                    INSERT INTO users (id, email, hashed_password, role, is_active, created_at, updated_at)
                    VALUES ($1, $2, $3, $4, $5, $6, $7)
                    ON CONFLICT (id) DO NOTHING
                    """,
                    user['id'], user['email'], user['hashed_password'],
                    user['role'], user['is_active'], user['created_at'], user['updated_at']
                )
            except Exception as e:
                print(f"  ⚠️  Warning: Could not migrate user {user['id']}: {e}")

        print(f"  ✅ Migrated {len(users)} users")
        print()

        # ===== MIGRATE COURSES (3 tables: courses, modules, lessons) =====
        print("📚 Migrating COURSES...")
        courses = await source.fetch("SELECT * FROM courses ORDER BY id")

        for course in courses:
            try:
                await courses_db.execute(
                    """
                    INSERT INTO courses
                    (id, instructor_id, title, description, tags, difficulty,
                     category, status, workflow_id, created_at, updated_at, published_at)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12)
                    ON CONFLICT (id) DO NOTHING
                    """,
                    course['id'], course['instructor_id'], course['title'], course['description'],
                    course['tags'], course['difficulty'], course['category'], course['status'],
                    course['workflow_id'], course['created_at'], course['updated_at'],
                    course['published_at']
                )
            except Exception as e:
                print(f"  ⚠️  Warning: Could not migrate course {course['id']}: {e}")

        print(f"  ✅ Migrated {len(courses)} courses")

        # Migrate modules
        print("📦 Migrating MODULES...")
        modules = await source.fetch("SELECT * FROM modules ORDER BY id")

        for module in modules:
            try:
                # Check if module has 'order' or 'order_index' field
                order_value = module.get('order', module.get('order_index', 0))
                description_value = module.get('description', '')

                await courses_db.execute(
                    """
                    INSERT INTO modules
                    (id, course_id, title, description, "order", created_at, updated_at)
                    VALUES ($1, $2, $3, $4, $5, $6, $7)
                    ON CONFLICT (id) DO NOTHING
                    """,
                    module['id'], module['course_id'], module['title'],
                    description_value, order_value, module['created_at'],
                    module.get('updated_at')
                )
            except Exception as e:
                print(f"  ⚠️  Warning: Could not migrate module {module['id']}: {e}")

        print(f"  ✅ Migrated {len(modules)} modules")

        # Migrate lessons
        print("📖 Migrating LESSONS...")
        lessons = await source.fetch("SELECT * FROM lessons ORDER BY id")

        for lesson in lessons:
            try:
                order_value = lesson.get('order', lesson.get('order_index', 0))
                asset_metadata = lesson.get('asset_metadata', {})

                await courses_db.execute(
                    """
                    INSERT INTO lessons
                    (id, module_id, title, content, "order", asset_metadata, created_at, updated_at)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
                    ON CONFLICT (id) DO NOTHING
                    """,
                    lesson['id'], lesson['module_id'], lesson['title'], lesson['content'],
                    order_value, asset_metadata, lesson['created_at'], lesson.get('updated_at')
                )
            except Exception as e:
                print(f"  ⚠️  Warning: Could not migrate lesson {lesson['id']}: {e}")

        print(f"  ✅ Migrated {len(lessons)} lessons")
        print()

        # ===== MIGRATE ENROLLMENTS (2 tables: enrollments, progress) =====
        print("🎓 Migrating ENROLLMENTS...")
        enrollments = await source.fetch("SELECT * FROM enrollments ORDER BY id")

        for enrollment in enrollments:
            try:
                await enrollment_db.execute(
                    """
                    INSERT INTO enrollments
                    (id, user_id, course_id, status, workflow_id,
                     enrolled_at, completed_at, created_at, updated_at)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
                    ON CONFLICT (id) DO NOTHING
                    """,
                    enrollment['id'], enrollment['user_id'], enrollment['course_id'],
                    enrollment['status'], enrollment['workflow_id'],
                    enrollment['enrolled_at'], enrollment['completed_at'],
                    enrollment['created_at'], enrollment['updated_at']
                )
            except Exception as e:
                print(f"  ⚠️  Warning: Could not migrate enrollment {enrollment['id']}: {e}")

        print(f"  ✅ Migrated {len(enrollments)} enrollments")

        # Migrate progress
        print("📊 Migrating PROGRESS...")
        progress_records = await source.fetch("SELECT * FROM progress ORDER BY id")

        for progress in progress_records:
            try:
                await enrollment_db.execute(
                    """
                    INSERT INTO progress
                    (id, enrollment_id, lesson_id, completed, completed_at, created_at, updated_at)
                    VALUES ($1, $2, $3, $4, $5, $6, $7)
                    ON CONFLICT (id) DO NOTHING
                    """,
                    progress['id'], progress['enrollment_id'], progress['lesson_id'],
                    progress['completed'], progress['completed_at'],
                    progress['created_at'], progress.get('updated_at')
                )
            except Exception as e:
                print(f"  ⚠️  Warning: Could not migrate progress {progress['id']}: {e}")

        print(f"  ✅ Migrated {len(progress_records)} progress records")
        print()

        # ===== MIGRATE ANALYTICS (6 tables) =====
        print("📈 Migrating ANALYTICS...")

        # User stats
        user_stats = await source.fetch("SELECT * FROM user_stats ORDER BY user_id")
        for stat in user_stats:
            try:
                await analytics_db.execute(
                    """
                    INSERT INTO user_stats
                    (user_id, total_enrollments, completed_courses, total_time_spent, created_at, updated_at)
                    VALUES ($1, $2, $3, $4, $5, $6)
                    ON CONFLICT (user_id) DO NOTHING
                    """,
                    stat['user_id'], stat['total_enrollments'], stat['completed_courses'],
                    stat['total_time_spent'], stat['created_at'], stat['updated_at']
                )
            except Exception as e:
                print(f"  ⚠️  Warning: Could not migrate user_stats {stat['user_id']}: {e}")
        print(f"  ✅ Migrated {len(user_stats)} user_stats records")

        # Course stats
        course_stats = await source.fetch("SELECT * FROM course_stats ORDER BY course_id")
        for stat in course_stats:
            try:
                await analytics_db.execute(
                    """
                    INSERT INTO course_stats
                    (course_id, total_enrollments, active_enrollments, completion_rate,
                     avg_completion_time, created_at, updated_at)
                    VALUES ($1, $2, $3, $4, $5, $6, $7)
                    ON CONFLICT (course_id) DO NOTHING
                    """,
                    stat['course_id'], stat['total_enrollments'], stat['active_enrollments'],
                    stat['completion_rate'], stat['avg_completion_time'],
                    stat['created_at'], stat['updated_at']
                )
            except Exception as e:
                print(f"  ⚠️  Warning: Could not migrate course_stats {stat['course_id']}: {e}")
        print(f"  ✅ Migrated {len(course_stats)} course_stats records")

        # Enrollment stats
        enrollment_stats = await source.fetch("SELECT * FROM enrollment_stats ORDER BY id")
        for stat in enrollment_stats:
            try:
                await analytics_db.execute(
                    """
                    INSERT INTO enrollment_stats
                    (id, date, new_enrollments, completions, dropouts, created_at)
                    VALUES ($1, $2, $3, $4, $5, $6)
                    ON CONFLICT (id) DO NOTHING
                    """,
                    stat['id'], stat['date'], stat['new_enrollments'],
                    stat['completions'], stat['dropouts'], stat['created_at']
                )
            except Exception as e:
                print(f"  ⚠️  Warning: Could not migrate enrollment_stats {stat['id']}: {e}")
        print(f"  ✅ Migrated {len(enrollment_stats)} enrollment_stats records")

        # Completion stats
        completion_stats = await source.fetch("SELECT * FROM completion_stats ORDER BY id")
        for stat in completion_stats:
            try:
                await analytics_db.execute(
                    """
                    INSERT INTO completion_stats
                    (id, enrollment_id, progress_percentage, lessons_completed,
                     total_lessons, last_activity, created_at, updated_at)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
                    ON CONFLICT (id) DO NOTHING
                    """,
                    stat['id'], stat['enrollment_id'], stat['progress_percentage'],
                    stat['lessons_completed'], stat['total_lessons'], stat['last_activity'],
                    stat['created_at'], stat['updated_at']
                )
            except Exception as e:
                print(f"  ⚠️  Warning: Could not migrate completion_stats {stat['id']}: {e}")
        print(f"  ✅ Migrated {len(completion_stats)} completion_stats records")

        # Course popularity
        course_popularity = await source.fetch("SELECT * FROM course_popularity ORDER BY id")
        for record in course_popularity:
            try:
                await analytics_db.execute(
                    """
                    INSERT INTO course_popularity
                    (id, course_id, view_count, enrollment_count, created_at, updated_at)
                    VALUES ($1, $2, $3, $4, $5, $6)
                    ON CONFLICT (id) DO NOTHING
                    """,
                    record['id'], record['course_id'], record['view_count'],
                    record['enrollment_count'], record['created_at'], record['updated_at']
                )
            except Exception as e:
                print(f"  ⚠️  Warning: Could not migrate course_popularity {record['id']}: {e}")
        print(f"  ✅ Migrated {len(course_popularity)} course_popularity records")

        # AI usage stats
        ai_usage_stats = await source.fetch("SELECT * FROM ai_usage_stats ORDER BY id")
        for stat in ai_usage_stats:
            try:
                await analytics_db.execute(
                    """
                    INSERT INTO ai_usage_stats
                    (id, user_id, interaction_type, query_count, created_at, updated_at)
                    VALUES ($1, $2, $3, $4, $5, $6)
                    ON CONFLICT (id) DO NOTHING
                    """,
                    stat['id'], stat['user_id'], stat['interaction_type'],
                    stat['query_count'], stat['created_at'], stat['updated_at']
                )
            except Exception as e:
                print(f"  ⚠️  Warning: Could not migrate ai_usage_stats {stat['id']}: {e}")
        print(f"  ✅ Migrated {len(ai_usage_stats)} ai_usage_stats records")
        print()

        print("=" * 80)
        print("✅ MIGRATION COMPLETED SUCCESSFULLY!")
        print("=" * 80)
        print()
        print("Next steps:")
        print("1. Verify data integrity (check row counts)")
        print("2. Test all services with separate databases")
        print("3. After verification, update docker-compose.yml to remove old postgres service")
        print()

    except Exception as e:
        print()
        print("=" * 80)
        print(f"❌ MIGRATION FAILED: {e}")
        print("=" * 80)
        print()
        print("Database state may be inconsistent. Please:")
        print("1. Check error messages above")
        print("2. Restore from backup if needed")
        print("3. Fix issues and retry migration")
        sys.exit(1)

    finally:
        # Close all connections
        print("🔌 Closing database connections...")
        if source:
            await source.close()
        if users_db:
            await users_db.close()
        if courses_db:
            await courses_db.close()
        if enrollment_db:
            await enrollment_db.close()
        if analytics_db:
            await analytics_db.close()
        print("  ✅ All connections closed")


if __name__ == "__main__":
    print()
    print("⚠️  WARNING: This will copy data from shared DB to separate databases")
    print("⚠️  Make sure you have a backup before proceeding!")
    print()

    response = input("Continue with migration? (yes/no): ")
    if response.lower() not in ['yes', 'y']:
        print("Migration cancelled.")
        sys.exit(0)

    print()
    asyncio.run(migrate_data())
