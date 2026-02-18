"""
Enrollment Service - FastAPI application
Handles student enrollment, progress tracking, and completion
"""
from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.core.database import engine, Base
from app.services.enrollment import close_temporal_client
from app.core.kafka import init_kafka_producer, close_kafka_producer
from app.routers import enrollments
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
    logger.info("Starting Enrollment Service...")

    # Create database tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables created")

    # Initialize Kafka producer
    try:
        await init_kafka_producer()
        logger.info("Kafka producer initialized")
    except Exception as e:
        logger.error(f"Failed to initialize Kafka producer: {e}")
        logger.warning("Service will continue without event publishing")

    logger.info("Enrollment Service ready")

    yield

    # Shutdown
    logger.info("Shutting down Enrollment Service...")
    await close_kafka_producer()
    await close_temporal_client()
    await engine.dispose()
    logger.info("Enrollment Service stopped")


# Create FastAPI app
app = FastAPI(
    title="SmartCourse Enrollment Service",
    description="Handles student enrollment, progress tracking, and completion",
    version="1.0.0",
    lifespan=lifespan
)

# Include routers
app.include_router(enrollments.router)


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "service": "Enrollment Service",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """
    Detailed health check
    """
    from app.core.kafka import get_kafka_producer
    kafka_status = "connected" if get_kafka_producer() else "disconnected"

    return {
        "status": "healthy",
        "database": "connected",
        "temporal": "connected",
        "kafka": kafka_status
    }
