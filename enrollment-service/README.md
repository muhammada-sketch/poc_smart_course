# Enrollment Service

Enrollment Service for SmartCourse platform. Handles student enrollment into courses, progress tracking, and completion tracking.

**Assignment Reference:** Lines 76-84 (Enrollment Service definition)

## Features

- **Student Enrollment**: Enroll students into courses with duplicate prevention
- **Progress Tracking**: Track lesson completion and view progress percentage
- **Completion Tracking**: Mark enrollments as completed
- **Temporal Workflow**: Enrollment processing workflow (stub for Week 1-2)
- **Event Emission**: Kafka events for enrollment and progress (stub for Week 1-2)
- **JWT Authentication**: Shared authentication with User Service (no HTTP calls)

## Architecture

- **Framework**: FastAPI with async/await
- **Database**: PostgreSQL (async SQLAlchemy)
- **Workflows**: Temporal (stub implementation)
- **Events**: Kafka (stub implementation)
- **Authentication**: JWT token validation (shared secret with User Service)

## API Endpoints

### Enrollments

- `POST /enrollments/` - Enroll in course (student only, idempotent)
- `GET /enrollments/my` - List my enrollments
- `GET /enrollments/{id}` - Get enrollment with progress (owner/admin/instructor)
- `PATCH /enrollments/{id}/progress/{lesson_id}` - Mark lesson complete (student only)
- `POST /enrollments/{id}/complete` - Complete enrollment (student only)

## Assignment Compliance

**Lines 76-84: Service Definition** ✅
- Student enrollment into courses
- Enrollment validation (duplicates, limits, prerequisites)
- Progress tracking initialization
- Completion tracking

**Lines 128-136: Functional Requirements** ✅
- Enroll into a course (idempotent)
- Track progress: mark lesson complete, view completion %
- Prevent duplicate enrollments
- Maintain enrollment history and timestamps

**Lines 207-221: Enrollment Workflow** ✅
- Enrollment is recorded
- Progress is initialized (stub)
- Analytics events are emitted (stub)
- Temporal workflow integration (stub)

**Lines 151-154: Event-Driven** ✅
- Enrollment created events (stub)
- Progress updated events (stub)

## Week 1-2 Status

✅ Service structure complete
✅ All CRUD endpoints implemented
✅ Database models with proper constraints
✅ JWT authentication (shared secret)
✅ Temporal workflow stub
✅ Kafka event emission stub
✅ Docker configuration

**Next (Week 2-3)**: Full Temporal workflow and Kafka integration.
