"""
Temporal workflow client for course publishing
Stub implementation - workflow definition will be created later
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


async def start_publishing_workflow(course_id: int, instructor_id: int) -> str:
    """
    Start course publishing workflow
    Returns workflow ID
    """
    try:
        client = await get_temporal_client()

        # Workflow ID format: publish-course-{course_id}-{timestamp}
        from datetime import datetime
        workflow_id = f"publish-course-{course_id}-{int(datetime.now().timestamp())}"

        # Import workflow and input classes
        from app.workflows.publishing_workflow import (
            CoursePublishingWorkflow,
            PublishingWorkflowInput
        )

        # Start workflow
        handle = await client.start_workflow(
            CoursePublishingWorkflow.run,
            PublishingWorkflowInput(
                course_id=course_id,
                instructor_id=instructor_id
            ),
            id=workflow_id,
            task_queue="course-publishing"
        )

        logger.info(f"✅ Started publishing workflow {workflow_id} for course {course_id}")
        return workflow_id

    except Exception as e:
        logger.error(f"Failed to start publishing workflow: {e}")
        raise


async def close_temporal_client():
    """Close Temporal client connection"""
    global temporal_client
    if temporal_client:
        await temporal_client.close()
        temporal_client = None
        logger.info("Temporal client closed")
