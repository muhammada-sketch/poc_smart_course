"""
Course Publishing Worker - Temporal Worker Process

Connects to Temporal and processes publishing workflow tasks.
Registers CoursePublishingWorkflow and all related activities.
"""
import asyncio
import logging
from temporalio.client import Client
from temporalio.worker import Worker

from app.core.config import get_settings
from app.workflows.publishing_workflow import CoursePublishingWorkflow
from app.workflows.publishing_activities import (
    validate_course_content,
    update_course_status,
    chunk_course_content,
    generate_embeddings,
    publish_course_event,
    update_cache,
    compensate_course_status,
    compensate_cache,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def run_worker():
    """
    Start the Temporal worker for course publishing
    """
    settings = get_settings()

    logger.info(f"Connecting to Temporal at {settings.temporal_host}")

    try:
        # Connect to Temporal
        client = await Client.connect(settings.temporal_host)
        logger.info("✅ Connected to Temporal server")

        # Create worker
        worker = Worker(
            client,
            task_queue="course-publishing",
            workflows=[CoursePublishingWorkflow],
            activities=[
                validate_course_content,
                update_course_status,
                chunk_course_content,
                generate_embeddings,
                publish_course_event,
                update_cache,
                compensate_course_status,
                compensate_cache,
            ],
        )

        logger.info("✅ Worker registered on task queue: course-publishing")
        logger.info("✅ Registered workflow: CoursePublishingWorkflow")
        logger.info("✅ Registered 8 activities")
        logger.info("🚀 Course publishing worker started and listening...")

        # Run worker (blocks until interrupted)
        await worker.run()

    except Exception as e:
        logger.error(f"❌ Worker failed: {e}")
        raise


def main():
    """Entry point for the worker"""
    try:
        asyncio.run(run_worker())
    except KeyboardInterrupt:
        logger.info("Worker stopped by user")
    except Exception as e:
        logger.error(f"Worker crashed: {e}")
        raise


if __name__ == "__main__":
    main()
