"""
Event emission service for Kafka
"""
from typing import Dict, Any
import json
import logging
from datetime import datetime
from app.core.config import get_settings
from app.core.kafka import get_kafka_producer

logger = logging.getLogger(__name__)
settings = get_settings()


async def emit_enrollment_created(
    enrollment_id: int,
    user_id: int,
    course_id: int,
    enrolled_at: datetime
) -> None:
    """
    Emit enrollment created event to Kafka
    Line 213 (Analytics events are emitted)
    """
    event = {
        "event_type": "enrollment.created",
        "event_id": f"enroll-{enrollment_id}-{int(datetime.now().timestamp())}",
        "timestamp": datetime.now().isoformat(),
        "data": {
            "enrollment_id": enrollment_id,
            "user_id": user_id,
            "course_id": course_id,
            "enrolled_at": enrolled_at.isoformat()
        }
    }

    try:
        # Get Kafka producer
        producer = get_kafka_producer()

        if producer:
            # Publish event to Kafka
            await producer.send(
                settings.kafka_topic_enrollment_created,
                value=json.dumps(event).encode('utf-8'),
                key=str(enrollment_id).encode('utf-8')  # For partitioning
            )
            logger.info(
                f"✅ Published event to {settings.kafka_topic_enrollment_created}: "
                f"enrollment_id={enrollment_id}"
            )
        else:
            logger.warning("Kafka producer not initialized, event not published")
            logger.info(f"EVENT (not published): {json.dumps(event, indent=2)}")

    except Exception as e:
        logger.error(f"Failed to emit enrollment created event: {e}")
        # Don't raise - event emission failure shouldn't block enrollment


async def emit_progress_updated(
    enrollment_id: int,
    user_id: int,
    lesson_id: int,
    completed: bool,
    completed_at: datetime = None
) -> None:
    """
    Emit progress updated event to Kafka
    """
    event = {
        "event_type": "progress.updated",
        "event_id": f"progress-{enrollment_id}-{lesson_id}-{int(datetime.now().timestamp())}",
        "timestamp": datetime.now().isoformat(),
        "data": {
            "enrollment_id": enrollment_id,
            "user_id": user_id,
            "lesson_id": lesson_id,
            "completed": completed,
            "completed_at": completed_at.isoformat() if completed_at else None
        }
    }

    try:
        # Get Kafka producer
        producer = get_kafka_producer()

        if producer:
            # Publish event to Kafka
            await producer.send(
                settings.kafka_topic_progress_updated,
                value=json.dumps(event).encode('utf-8'),
                key=str(enrollment_id).encode('utf-8')  # For partitioning
            )
            logger.info(
                f"✅ Published event to {settings.kafka_topic_progress_updated}: "
                f"enrollment_id={enrollment_id}, lesson_id={lesson_id}"
            )
        else:
            logger.warning("Kafka producer not initialized, event not published")
            logger.info(f"EVENT (not published): {json.dumps(event, indent=2)}")

    except Exception as e:
        logger.error(f"Failed to emit progress updated event: {e}")
        # Don't raise - event emission failure shouldn't block progress update
