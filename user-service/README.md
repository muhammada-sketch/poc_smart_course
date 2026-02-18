# SmartCourse User Service

User Service for SmartCourse platform - Week 1 deliverable.

## Responsibilities

- User registration
- Role management (student / instructor / admin)
- Authentication & authorization (JWT with HS256)
- Exposes user metadata to other services

## Technology Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL with async SQLAlchemy
- **Authentication**: JWT (HS256) with bcrypt password hashing
- **Python**: 3.11+

## Project Structure

```
user-service/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── database.py          # Database connection and session management
│   ├── dependencies.py      # Authentication dependencies
│   ├── core/
│   │   ├── config.py        # Settings management
│   │   └── security.py      # JWT and password hashing
│   ├── models/
│   │   └── user.py          # User SQLAlchemy model
│   ├── schemas/
│   │   └── user.py          # Pydantic schemas
│   ├── routers/
│   │   ├── auth.py          # Registration and login endpoints
│   │   └── users.py         # User profile and role management
│   └── crud/
│       └── user.py          # Database operations
├── Dockerfile
├── requirements.txt
├── .env.example
└── README.md
```

## API Endpoints

### Authentication

- **POST /auth/register** - Register new user (default role: student)
  ```json
  {
    "email": "user@example.com",
    "password": "password123",
    "name": "John Doe"
  }
  ```

- **POST /auth/login** - Login and get JWT token
  ```json
  {
    "email": "user@example.com",
    "password": "password123"
  }
  ```

### Users

- **GET /users/me** - Get current user profile (requires authentication)
- **GET /users/{id}** - Get user metadata by ID (for other services)
- **PATCH /users/{id}/role** - Update user role (admin only)
  ```json
  {
    "role": "instructor"
  }
  ```

## Setup and Running

### Using Docker Compose (Recommended)

1. From the project root directory:
```bash
docker-compose up -d
```

2. Check logs:
```bash
docker-compose logs -f user-service
```

3. Access the API:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Local Development

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment:
```bash
cp .env.example .env
# Edit .env with your settings
```

4. Run PostgreSQL (if not using Docker):
```bash
docker run -d \
  --name postgres \
  -e POSTGRES_DB=smartcourse \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=secret \
  -p 5432:5432 \
  postgres:16-alpine
```

5. Run the service:
```bash
uvicorn app.main:app --reload
```

## Testing the API

### Register a new user:
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student@example.com",
    "password": "password123",
    "name": "Test Student"
  }'
```

### Login:
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student@example.com",
    "password": "password123"
  }'
```

### Get current user profile:
```bash
curl -X GET http://localhost:8000/users/me \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

## Database Migrations

For MVP, tables are auto-created on startup. For production:

```bash
# Initialize Alembic (when ready for Week 2+)
alembic init alembic

# Create migration
alembic revision --autogenerate -m "Initial migration"

# Apply migration
alembic upgrade head
```

## Roles

- **student** (default): Regular learner
- **instructor**: Course creator and manager
- **admin**: Full system access, can manage user roles

## Security Notes

- **JWT_SECRET_KEY**: MUST be changed in production (use strong random key)
- Password minimum length: 8 characters (enforced by Pydantic)
- Passwords are hashed using bcrypt
- JWT tokens expire in 30 minutes (configurable)

## Future Enhancements

- Email verification
- Password reset functionality
- Refresh tokens
- OAuth integration
- Rate limiting
- API key authentication for inter-service communication
- User profile updates
- Account activation/deactivation

## Alignment with Assignment

This service fulfills Week 1 requirements:
- ✅ User registration and authentication
- ✅ Role management (student/instructor/admin)
- ✅ JWT-based authorization
- ✅ Metadata exposure endpoint for other services
- ✅ FastAPI with async SQLAlchemy
- ✅ PostgreSQL database
- ✅ Docker containerization
- ✅ Clean architecture with separation of concerns

---

**Week 1 Deliverable Complete** ✓
