"""
Enrollment Processing Worker - Temporal Worker Process

Connects to Temporal and processes enrollment workflow tasks.
Registers EnrollmentProcessingWorkflow and all related activities.
"""
import asyncio
import logging
from temporalio.client import Client
from temporalio.worker import Worker

from app.core.config import get_settings
from app.workflows.enrollment_workflow import EnrollmentProcessingWorkflow
from app.workflows.enrollment_activities import (
    validate_enrollment,
    check_prerequisites,
    check_capacity,
    initialize_progress,
    emit_enrollment_event,
    send_notification,
    compensate_enrollment_status,
    compensate_progress,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def run_worker():
    """
    Start the Temporal worker for enrollment processing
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
            task_queue="enrollment-processing",
            workflows=[EnrollmentProcessingWorkflow],
            activities=[
                validate_enrollment,
                check_prerequisites,
                check_capacity,
                initialize_progress,
                emit_enrollment_event,
                send_notification,
                compensate_enrollment_status,
                compensate_progress,
            ],
        )

        logger.info("✅ Worker registered on task queue: enrollment-processing")
        logger.info("✅ Registered workflow: EnrollmentProcessingWorkflow")
        logger.info("✅ Registered 8 activities")
        logger.info("🚀 Enrollment processing worker started and listening...")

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
