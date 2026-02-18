"""
Main entry point for Analytics Service
Runs both Kafka consumer and FastAPI server
"""
import asyncio
import logging
import uvicorn
from app.consumers.event_consumer import AnalyticsEventConsumer
from app.core.database import init_db

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def run_services():
    """
    Run both Kafka consumer and FastAPI server
    """
    # Initialize database
    logger.info("Initializing database...")
    await init_db()
    logger.info("Database initialized")

    # Create consumer
    consumer = AnalyticsEventConsumer()

    # Start consumer in background
    consumer_task = asyncio.create_task(consumer.start())
    logger.info("Kafka consumer started in background")

    # Start FastAPI server in background
    config = uvicorn.Config(
        "app.api:app",
        host="0.0.0.0",
        port=8003,
        log_level="info",
        reload=False
    )
    server = uvicorn.Server(config)
    server_task = asyncio.create_task(server.serve())
    logger.info("FastAPI server started on port 8003")

    # Wait for both tasks
    try:
        await asyncio.gather(consumer_task, server_task)
    except KeyboardInterrupt:
        logger.info("Shutting down services...")
        await consumer.stop()
    except Exception as e:
        logger.error(f"Services error: {e}", exc_info=True)
        await consumer.stop()


if __name__ == "__main__":
    logger.info("Starting Analytics Service...")
    logger.info("Analytics Service: Event-driven aggregation service")

    try:
        asyncio.run(run_services())
    except KeyboardInterrupt:
        logger.info("Analytics Service stopped by user")
    except Exception as e:
        logger.error(f"Analytics Service failed: {e}", exc_info=True)
