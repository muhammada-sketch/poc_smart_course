# Course Management Service

Course Management Service for SmartCourse platform. Handles course creation, modules, lessons, and publishing workflows with Temporal.

## Features

- **Course Management**: CRUD operations for courses (instructor-only)
- **Module Management**: Organize courses into modules
- **Lesson Management**: Markdown content with asset metadata
- **Publishing Workflow**: Temporal workflow integration (stub for Week 1)
- **Redis Caching**: Write-through cache strategy for course retrieval
- **JWT Authentication**: Shared authentication with User Service (no HTTP calls)

## Architecture

- **Framework**: FastAPI with async/await
- **Database**: PostgreSQL (async SQLAlchemy)
- **Caching**: Redis write-through strategy
- **Workflows**: Temporal (stub implementation)
- **Authentication**: JWT token validation (shared secret with User Service)

## API Endpoints

### Courses

- `POST /courses` - Create course (instructor only)
- `GET /courses` - List courses (with optional my_courses=true filter)
- `GET /courses/{id}` - Get course by ID (cached)
- `PUT /courses/{id}` - Update course (owner only)
- `POST /courses/{id}/publish` - Publish course (triggers workflow)
- `DELETE /courses/{id}` - Delete course (owner only)

### Modules

- `POST /courses/{course_id}/modules` - Create module
- `GET /courses/{course_id}/modules` - List modules
- `GET /courses/{course_id}/modules/{module_id}` - Get module
- `PUT /courses/{course_id}/modules/{module_id}` - Update module
- `DELETE /courses/{course_id}/modules/{module_id}` - Delete module

### Lessons

- `POST /courses/{course_id}/modules/{module_id}/lessons` - Create lesson
- `GET /courses/{course_id}/modules/{module_id}/lessons` - List lessons
- `GET /courses/{course_id}/modules/{module_id}/lessons/{lesson_id}` - Get lesson
- `PUT /courses/{course_id}/modules/{module_id}/lessons/{lesson_id}` - Update lesson
- `DELETE /courses/{course_id}/modules/{module_id}/lessons/{lesson_id}` - Delete lesson

## Setup

1. Ensure User Service is running (need JWT token)
2. Build and start Course Service:

```bash
cd /Users/emumba/IntelliJProjects/SmartCourse/SmartCourse
docker-compose up -d course-service redis temporal temporal-ui
```

3. Check logs:

```bash
docker-compose logs -f course-service
```

4. Access Temporal UI: http://localhost:8088

## Testing

### 1. Get JWT Token from User Service

First, register as instructor in User Service:

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "instructor@example.com",
    "password": "SecurePass123",
    "full_name": "John Instructor",
    "role": "instructor"
  }'
```

Login to get token:

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "instructor@example.com",
    "password": "SecurePass123"
  }'
```

Copy the `access_token` from response.

### 2. Create a Course

```bash
curl -X POST http://localhost:8001/courses \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -d '{
    "title": "Introduction to Python",
    "description": "Learn Python programming from scratch",
    "tags": ["python", "programming", "beginner"],
    "difficulty": "beginner",
    "category": "Programming"
  }'
```

### 3. Get Course (with caching)

```bash
curl http://localhost:8001/courses/1 \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

First request: fetched from DB + cached in Redis
Second request: served from Redis cache

### 4. Create Module

```bash
curl -X POST http://localhost:8001/courses/1/modules \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -d '{
    "title": "Getting Started",
    "order": 1
  }'
```

### 5. Create Lesson with Markdown Content

```bash
curl -X POST http://localhost:8001/courses/1/modules/1/lessons \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -d '{
    "title": "Installing Python",
    "content": "# Installing Python\n\nFollow these steps:\n\n1. Download from python.org\n2. Run installer\n3. Verify installation",
    "order": 1,
    "asset_metadata": {
      "video_url": "https://example.com/video.mp4",
      "duration_minutes": 15
    }
  }'
```

### 6. Publish Course (Temporal Workflow)

```bash
curl -X POST http://localhost:8001/courses/1/publish \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

Response includes `workflow_id` - check in Temporal UI at http://localhost:8088

### 7. List My Courses

```bash
curl http://localhost:8001/courses?my_courses=true \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## Database Models

### Course
- id, instructor_id, title, description
- tags (array), difficulty (enum), category
- status (DRAFT/PUBLISHING/READY)
- workflow_id, created_at, updated_at, published_at

### Module
- id, course_id, title, order
- created_at, updated_at

### Lesson
- id, module_id, title, content (Markdown)
- order, asset_metadata (JSON)
- created_at, updated_at

## Caching Strategy

**Write-Through Cache** (per assignment line 205):

1. **GET /courses/{id}**:
   - Check Redis cache first
   - If miss: fetch from PostgreSQL
   - Store in Redis with TTL (1 hour default)
   - Return data

2. **PUT /courses/{id}**:
   - Update database
   - Invalidate Redis cache
   - Next GET will repopulate cache

3. **DELETE /courses/{id}**:
   - Delete from database
   - Invalidate Redis cache

## Security

- **Authentication**: JWT bearer token (shared with User Service)
- **Authorization**:
  - All endpoints require authentication
  - Course CRUD requires `instructor` role
  - Update/Delete require ownership verification
- **No HTTP Calls**: Course Service validates JWT locally using shared secret

## Configuration

Environment variables:

- `DATABASE_URL`: PostgreSQL connection string
- `JWT_SECRET_KEY`: Must match User Service secret
- `JWT_ALGORITHM`: HS256
- `REDIS_URL`: Redis connection string
- `CACHE_TTL`: Cache expiration in seconds (default 3600)
- `TEMPORAL_HOST`: Temporal server address
- `DEBUG`: Enable debug mode

## Week 1 Completion Status

✅ Course CRUD with instructor authentication
✅ Module & Lesson management
✅ Markdown content storage
✅ Asset metadata (mocked file storage)
✅ Redis write-through caching
✅ Temporal workflow stub (publishing)
✅ JWT authentication (no HTTP calls)
✅ Docker + docker-compose setup

**Next (Week 2)**: Implement full Temporal workflow with saga pattern for publishing.
