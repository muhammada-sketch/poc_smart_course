"""
Course Management Service - FastAPI application
Handles course creation, publishing workflows, and Redis caching
"""
from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.core.database import engine, Base
from app.core.cache import init_redis, close_redis
from app.core.kafka import init_kafka_producer, close_kafka_producer
from app.services.publishing import close_temporal_client
from app.routers import courses, modules, lessons
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager
    Handles startup and shutdown events
    """
    # Startup
    logger.info("Starting Course Management Service...")

    # Create database tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables created")

    # Initialize Redis
    await init_redis()
    logger.info("Redis initialized")

    # Initialize Kafka producer
    try:
        await init_kafka_producer()
        logger.info("Kafka producer initialized")
    except Exception as e:
        logger.error(f"Failed to initialize Kafka producer: {e}")
        logger.warning("Service will continue without event publishing")

    logger.info("Course Management Service ready")

    yield

    # Shutdown
    logger.info("Shutting down Course Management Service...")
    await close_kafka_producer()
    await close_redis()
    await close_temporal_client()
    await engine.dispose()
    logger.info("Course Management Service stopped")


# Create FastAPI app
app = FastAPI(
    title="Course Management Service",
    description="Handles course creation, modules, lessons, and publishing workflows",
    version="1.0.0",
    lifespan=lifespan
)

# Include routers
app.include_router(courses.router)
app.include_router(modules.router)
app.include_router(lessons.router)


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "service": "Course Management Service",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    from app.core.kafka import get_kafka_producer
    kafka_status = "connected" if get_kafka_producer() else "disconnected"

    return {
        "status": "healthy",
        "database": "connected",
        "redis": "connected",
        "temporal": "connected",
        "kafka": kafka_status
    }
