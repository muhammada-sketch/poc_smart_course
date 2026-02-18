"""
Main event consumer that handles all events
"""
from aiokafka import AIOKafkaConsumer
from sqlalchemy.ext.asyncio import AsyncSession
import json
import logging
import asyncio
from typing import Dict, Any
from app.core.config import get_settings
from app.core.database import AsyncSessionLocal
from app.services import aggregation

logger = logging.getLogger(__name__)
settings = get_settings()


class AnalyticsEventConsumer:
    """
    Main consumer for all analytics events
    """

    def __init__(self):
        self.consumer = None
        self.processed_events = set()  # Track processed events to avoid duplicates
        self.running = False

    async def start(self):
        """Start consuming events"""
        self.consumer = AIOKafkaConsumer(
            settings.kafka_topic_enrollment_created,
            settings.kafka_topic_progress_updated,
            settings.kafka_topic_course_published,
            settings.kafka_topic_ai_interaction,
            bootstrap_servers=settings.kafka_bootstrap_servers,
            group_id=settings.kafka_group_id,
            value_deserializer=lambda m: json.loads(m.decode('utf-8')),
            auto_offset_reset='earliest',  # Start from beginning for replayability
            enable_auto_commit=True,
            consumer_timeout_ms=1000
        )

        await self.consumer.start()
        self.running = True
        logger.info("Analytics event consumer started")

        try:
            await self.consume_events()
        finally:
            await self.stop()

    async def stop(self):
        """Stop consuming events"""
        self.running = False
        if self.consumer:
            await self.consumer.stop()
            logger.info("Analytics event consumer stopped")

    async def consume_events(self):
        """
        Main event consumption loop
        """
        try:
            async for message in self.consumer:
                if not self.running:
                    break

                event = message.value
                event_type = event.get("event_type")
                event_id = event.get("event_id")

                if event_id in self.processed_events:
                    logger.debug(f"Skipping duplicate event: {event_id}")
                    continue

                try:
                    await self.handle_event(event_type, event)
                    self.processed_events.add(event_id)

                    # Limit memory usage of processed events set
                    if len(self.processed_events) > 10000:
                        self.processed_events.clear()

                    logger.info(f"Processed event: {event_type} - {event_id}")

                except Exception as e:
                    logger.error(f"Error processing event {event_id}: {e}", exc_info=True)

        except asyncio.CancelledError:
            logger.info("Consumer loop cancelled")
        except Exception as e:
            logger.error(f"Consumer loop error: {e}", exc_info=True)

    async def handle_event(self, event_type: str, event: Dict[str, Any]):
        """
        Route events to appropriate handlers
        """
        async with AsyncSessionLocal() as db:
            data = event.get("data", {})

            if event_type == "enrollment.created":
                #(Enrollment created)
                await aggregation.update_enrollment_metrics(db, data)

            elif event_type == "progress.updated":
                # (Progress updated)
                await aggregation.update_progress_metrics(db, data)

                # Check if enrollment is completed
                if data.get("completed"):
                    await aggregation.update_completion_metrics(db, data)

            elif event_type == "course.published":
                # (Course published)
                await aggregation.update_course_published_metrics(db, data)

            elif event_type == "ai.interaction":
                #(AI interactions)
                await aggregation.update_ai_usage_metrics(db, data)

            else:
                logger.warning(f"Unknown event type: {event_type}")


async def run_consumer():
    """
    Main entry point for consumer
    """
    consumer = AnalyticsEventConsumer()
    try:
        await consumer.start()
    except KeyboardInterrupt:
        logger.info("Consumer interrupted by user")
    except Exception as e:
        logger.error(f"Consumer failed: {e}", exc_info=True)
    finally:
        await consumer.stop()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    asyncio.run(run_consumer())
