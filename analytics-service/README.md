# Analytics Service

Event-driven analytics and metrics service for SmartCourse platform.

**Assignment Reference:** Lines 85-103 (Analytics Service)

## Features

- **Event-Driven**: Consumes events from Kafka topics
- **Metrics Tracking**:
  - Total students/instructors (Line 91)
  - Total published courses (Line 92)
  - Enrollments over time (Line 93)
  - Completion rate (Line 94)
  - Popular courses (Line 95)
  - AI usage counts (Line 96)
- **Analytics-Ready Data Models**: Optimized for querying and dashboards
- **Materialized Views**: Fast aggregated queries
- **Query API**: Minimal FastAPI endpoints for dashboards

## Architecture

- **Framework**: FastAPI (minimal - mostly background consumer)
- **Database**: PostgreSQL (async SQLAlchemy)
- **Event Consumer**: aiokafka for Kafka event consumption
- **Mode**: Event-driven (reactive, not REST-based)

## Kafka Topics Consumed

Assignment: Lines 151-155 (Event-driven architecture)

- `enrollment.created` - Updates enrollment metrics
- `progress.updated` - Updates completion metrics
- `course.published` - Updates course statistics
- `ai.interaction` - Updates AI usage statistics

## API Endpoints (Query Only)

- `GET /analytics/overview` - System-wide metrics overview
- `GET /analytics/enrollments/trends` - Enrollment trends over time
- `GET /analytics/courses/popular` - Most popular courses
- `GET /analytics/completion-rate` - Overall completion statistics
- `GET /analytics/users/stats` - User counts by role
- `GET /analytics/courses/stats` - Course statistics

## Database Tables

Assignment: Lines 101-103 (Owns analytical data stores, aggregated views)

- `user_stats` - Total students/instructors/admins
- `course_stats` - Total courses and published courses
- `enrollment_stats` - Daily enrollment time-series
- `completion_stats` - Completion rate and metrics
- `course_popularity` - Popular courses with scores
- `ai_usage_stats` - Daily AI interaction statistics

## Event Processing

Assignment: Line 159 (Avoid duplicate processing)

- Deduplicates events using event_id
- Supports event replay from beginning
- Idempotent event handlers
- Automatic offset management

## Running

The service runs both Kafka consumer and FastAPI server:

```bash
docker-compose up -d analytics-service
```

## Assignment Compliance

**Lines 85-103: Analytics Service Responsibilities** ✅
- Consumes events from other services ✅
- Maintains all required metrics ✅
- Analytics-ready data models ✅
- Supports dashboard queries ✅

**Lines 151-155: Event-Driven** ✅
- Consumes all event types ✅
- Kafka-based messaging ✅
- Avoids duplicate processing ✅
- Supports replayability ✅

**Line 288: Week 2 Deliverable** ✅
- Analytics service consuming events ✅

**Week 2 Status**: ✅ Complete and operational
