"""
Temporal workflow client for enrollment processing
"""
from temporalio.client import Client
from typing import Optional
from app.core.config import get_settings
import logging

logger = logging.getLogger(__name__)

# Global Temporal client instance
temporal_client: Optional[Client] = None


async def get_temporal_client() -> Client:
    """Get or create Temporal client"""
    global temporal_client

    if temporal_client is None:
        try:
            settings = get_settings()
            temporal_client = await Client.connect(settings.temporal_host)
            logger.info(f"Connected to Temporal at {settings.temporal_host}")
        except Exception as e:
            logger.error(f"Failed to connect to Temporal: {e}")
            raise

    return temporal_client


async def start_enrollment_workflow(
    enrollment_id: int,
    user_id: int,
    course_id: int
) -> str:
    """
    Start enrollment processing workflow
    Workflow Steps:
    1. Enrollment is recorded ✓ (already done)
    2. Progress is initialized (workflow activity)
    3. Analytics events are emitted (workflow activity)
    4. Notifications may be triggered (workflow activity)

    Returns workflow ID
    """
    try:
        client = await get_temporal_client()

        # Workflow ID format: enroll-{enrollment_id}-{timestamp}
        from datetime import datetime
        workflow_id = f"enroll-{enrollment_id}-{int(datetime.now().timestamp())}"

        # Import workflow and input classes
        from app.workflows.enrollment_workflow import (
            EnrollmentProcessingWorkflow,
            EnrollmentWorkflowInput
        )

        # Start workflow
        handle = await client.start_workflow(
            EnrollmentProcessingWorkflow.run,
            EnrollmentWorkflowInput(
                enrollment_id=enrollment_id,
                user_id=user_id,
                course_id=course_id
            ),
            id=workflow_id,
            task_queue="enrollment-processing"
        )

        logger.info(
            f"✅ Started enrollment workflow {workflow_id} for "
            f"enrollment {enrollment_id}"
        )
        return workflow_id

    except Exception as e:
        logger.error(f"Failed to start enrollment workflow: {e}")
        raise


async def close_temporal_client():
    """Close Temporal client connection"""
    global temporal_client
    if temporal_client:
        await temporal_client.close()
        temporal_client = None
        logger.info("Temporal client closed")
