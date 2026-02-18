"""
Event emission service for Kafka - Course Service
"""
from typing import Dict, Any
import json
import logging
from datetime import datetime
from app.core.config import get_settings
from app.core.kafka import get_kafka_producer

logger = logging.getLogger(__name__)
settings = get_settings()


async def emit_course_published(
    course_id: int,
    instructor_id: int,
    title: str,
    status: str,
    published_at: datetime
) -> None:
    """
    Emit course published event to Kafka
    """
    event = {
        "event_type": "course.published",
        "event_id": f"course-{course_id}-{int(datetime.now().timestamp())}",
        "timestamp": datetime.now().isoformat(),
        "data": {
            "course_id": course_id,
            "instructor_id": instructor_id,
            "title": title,
            "status": status,
            "published_at": published_at.isoformat()
        }
    }

    try:
        # Get Kafka producer
        producer = get_kafka_producer()

        if producer:
            # Publish event to Kafka
            await producer.send(
                settings.kafka_topic_course_published,
                value=json.dumps(event).encode('utf-8'),
                key=str(course_id).encode('utf-8')  # For partitioning
            )
            logger.info(
                f"✅ Published event to {settings.kafka_topic_course_published}: "
                f"course_id={course_id}, title='{title}'"
            )
        else:
            logger.warning("Kafka producer not initialized, event not published")
            logger.info(f"EVENT (not published): {json.dumps(event, indent=2)}")

    except Exception as e:
        logger.error(f"Failed to emit course published event: {e}")
        # Don't raise - event emission failure shouldn't block course publishing
