# SmartCourse - Intelligent Learning Management Platform

A modern, scalable Learning Management System (LMS) built with microservices architecture, featuring course management, student enrollment tracking, real-time analytics, and event-driven architecture.

## 🏗️ Architecture

SmartCourse follows a **microservices architecture** with **database-per-service** pattern, ensuring service isolation and independent scalability.

### Core Services

- **User Service** (Port 8000) - Authentication, authorization, and user management
- **Course Service** (Port 8001) - Course creation, modules, lessons, and publishing workflows
- **Enrollment Service** (Port 8002) - Student enrollments and progress tracking
- **Analytics Service** (Port 8003) - Real-time metrics, insights, and reporting

### Infrastructure Components

- **PostgreSQL** (4 separate databases) - One database per service for data isolation
- **Redis** - Write-through caching for course data
- **Apache Kafka** - Event streaming and inter-service communication
- **Temporal** - Workflow orchestration with Saga pattern for distributed transactions

## 🚀 Key Features

### Course Management
- Create and organize courses with modules and lessons
- Multi-step publishing workflow with validation
- Content categorization and tagging
- Difficulty levels and prerequisites

### Student Experience
- Browse and enroll in courses
- Track learning progress per lesson
- View completion percentages
- Automated progress updates

### Analytics & Insights
- Real-time enrollment trends
- Course popularity metrics
- Completion rate tracking
- Student engagement statistics

### Technical Excellence
- **Event-Driven Architecture** - Async communication via Kafka
- **Distributed Workflows** - Temporal-based orchestration with compensation
- **Caching Strategy** - Hybrid write-through + cache-aside pattern
- **RBAC** - Role-based access control (Admin, Instructor, Student)
- **Idempotency** - Safe retries and duplicate prevention

## 🛠️ Technology Stack

| Layer | Technology |
|-------|-----------|
| **Framework** | FastAPI (Python 3.11+) |
| **Databases** | PostgreSQL 16 (4 instances) |
| **Cache** | Redis 7 |
| **Message Broker** | Apache Kafka 3.x |
| **Workflow Engine** | Temporal |
| **ORM** | SQLAlchemy (async) |
| **API Documentation** | OpenAPI 3.0 (Swagger UI) |
| **Containerization** | Docker & Docker Compose |

## 📋 Prerequisites

- Docker & Docker Compose
- Python 3.11+ (for local development)
- 8GB RAM minimum
- Ports 5432-5435, 6379, 7233, 8000-8003, 8088, 9092 available

## 🚀 Quick Start

### 1. Clone and Start Services

```bash
# Start all services
docker-compose up -d

# Check all containers are running
docker-compose ps
```

### 2. Verify Services

```bash
# Health check (automated script)
chmod +x test-all-services.sh
./test-all-services.sh
```

### 3. Access APIs

- **User Service**: http://localhost:8000/docs
- **Course Service**: http://localhost:8001/docs
- **Enrollment Service**: http://localhost:8002/docs
- **Analytics Service**: http://localhost:8003/docs
- **Temporal UI**: http://localhost:8088

## 📚 API Usage

### Authentication

All endpoints (except registration/login) require JWT authentication:

```bash
# Register a new user
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "instructor@example.com",
    "password": "secure_password",
    "role": "instructor"
  }'

# Login to get JWT token
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=instructor@example.com&password=secure_password"
```

### Create a Course (Instructor)

```bash
curl -X POST http://localhost:8001/courses/ \
  -H "Authorization: Bearer <JWT_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Python for Beginners",
    "description": "Learn Python from scratch",
    "difficulty": "BEGINNER",
    "category": "Programming",
    "tags": ["python", "programming", "basics"]
  }'
```

### Enroll in Course (Student)

```bash
curl -X POST http://localhost:8002/enrollments/ \
  -H "Authorization: Bearer <JWT_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"course_id": 1}'
```

### View Analytics

```bash
# Enrollment trends (last 7 days)
curl http://localhost:8003/analytics/enrollments/trends?days=7

# Popular courses
curl http://localhost:8003/analytics/courses/popular?limit=10
```

## 🏛️ Architecture Patterns

### Database-per-Service
Each microservice owns its database, ensuring:
- **Data isolation** - No cross-database queries
- **Independent scaling** - Scale services independently
- **Technology flexibility** - Each service can use different DB tech
- **Failure isolation** - Database issues don't cascade

### Event-Driven Communication
Services communicate asynchronously via Kafka:
- `course.published` - Course publishing completed
- `enrollment.created` - New student enrollment
- `progress.updated` - Lesson completion

### Write-Through Caching
Course data uses hybrid caching:
- **Writes**: Write to DB + cache simultaneously
- **Reads**: Check cache → DB on miss → populate cache
- **TTL**: 1 hour automatic expiration

### Temporal Workflows

#### Course Publishing Workflow
1. Validate course has modules and lessons
2. Update status to PUBLISHING
3. Chunk content (placeholder for RAG)
4. Generate embeddings (placeholder)
5. Publish Kafka event
6. Update cache
7. Update status to READY

**Saga Compensation**: Rollback on failure (revert status, clear cache)

#### Enrollment Processing Workflow
1. Validate enrollment
2. Check prerequisites
3. Check course capacity
4. Initialize progress for all lessons
5. Emit enrollment event
6. Send notification

**Saga Compensation**: Delete progress records on failure

## 📊 Monitoring

### Temporal UI
Monitor workflow executions at http://localhost:8088
- View running workflows
- Inspect workflow history
- Debug failures
- Retry failed workflows

### Service Logs
```bash
# View service logs
docker logs smartcourse-user-service -f
docker logs smartcourse-course-service -f
docker logs smartcourse-enrollment-service -f
docker logs smartcourse-analytics-service -f

# View worker logs
docker logs smartcourse-course-worker -f
docker logs smartcourse-enrollment-worker -f
```

### Kafka Topics
```bash
# List topics
docker exec smartcourse-kafka kafka-topics --list --bootstrap-server localhost:9092

# View messages
docker exec smartcourse-kafka kafka-console-consumer \
  --bootstrap-server localhost:9092 \
  --topic enrollment.created \
  --from-beginning
```

## 🧪 Testing

### System Health Check
Comprehensive test script verifying all components:

```bash
./test-all-services.sh
```

Checks:
- ✅ All 8 infrastructure ports
- ✅ All 4 microservice APIs
- ✅ User registration and authentication
- ✅ Course CRUD operations
- ✅ Enrollment workflows
- ✅ Redis caching
- ✅ Kafka event streaming
- ✅ Temporal workflows

### Manual Testing
Use the interactive API documentation (Swagger UI) at each service's `/docs` endpoint.

## 🗂️ Project Structure

```
SmartCourse/
├── user-service/          # Authentication & user management
│   ├── app/
│   │   ├── routers/       # API endpoints
│   │   ├── models/        # Database models
│   │   ├── schemas/       # Pydantic schemas
│   │   └── core/          # Config, security, database
│   └── requirements.txt
├── course-service/        # Course management
│   ├── app/
│   │   ├── routers/       # API endpoints
│   │   ├── workflows/     # Temporal workflows & activities
│   │   ├── workers/       # Temporal workers
│   │   └── core/          # Cache, Kafka, database
│   └── requirements.txt
├── enrollment-service/    # Enrollment & progress tracking
│   ├── app/
│   │   ├── routers/       # API endpoints
│   │   ├── workflows/     # Temporal workflows & activities
│   │   ├── workers/       # Temporal workers
│   │   └── services/      # Business logic
│   └── requirements.txt
├── analytics-service/     # Metrics & reporting
│   ├── app/
│   │   ├── routers/       # API endpoints
│   │   ├── consumers/     # Kafka event consumers
│   │   └── services/      # Aggregation logic
│   └── requirements.txt
├── docker-compose.yml     # All services orchestration
└── test-all-services.sh   # Health check script
```

## 🔐 Security

- **JWT Authentication** - Token-based auth with expiration
- **Password Hashing** - bcrypt with salt
- **RBAC** - Role-based permissions (Admin, Instructor, Student)
- **Input Validation** - Pydantic schemas for all inputs
- **SQL Injection Prevention** - SQLAlchemy ORM with parameterized queries

## 📈 Scalability

The architecture supports horizontal scaling:

- **Stateless Services** - All services can scale independently
- **Database Sharding** - Each service DB can be sharded
- **Cache Invalidation** - Write-through pattern keeps cache consistent
- **Event Replay** - Kafka consumer groups support multiple instances
- **Workflow Scaling** - Temporal workers can scale independently

## 🛣️ Roadmap

### Phase 1: Core Platform ✅
- ✅ User authentication and management
- ✅ Course CRUD with modules and lessons
- ✅ Student enrollment and progress tracking
- ✅ Real-time analytics and insights

### Phase 2: AI-Powered Learning (In Progress)
- 🔄 Intelligent Q&A with RAG (Retrieval Augmented Generation)
- 🔄 Course content search with vector embeddings
- 🔄 Automated quiz generation
- 🔄 Personalized learning recommendations

### Phase 3: Advanced Features (Planned)
- 📅 Observability stack (Prometheus, Grafana, Jaeger)
- 📅 Advanced caching strategies
- 📅 Performance optimization
- 📅 Rate limiting and circuit breakers

## 🤝 Support

For questions or issues:
- Review API documentation at `/docs` endpoints
- Check Temporal UI for workflow status
- Review service logs via Docker

## 📄 License

Proprietary - All rights reserved

---

**Built with ❤️ using modern microservices architecture**
