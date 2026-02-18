"""
Base Kafka consumer
"""
from aiokafka import AIOKafkaConsumer
from typing import Callable, List
import json
import logging
from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class BaseKafkaConsumer:

   #Base class for Kafka consumers



    def __init__(self, topics: List[str], group_id: str):
        self.topics = topics
        self.group_id = group_id
        self.consumer = None
        self.processed_event_ids = set()  # Track processed events to avoid duplicates

    async def start(self):
        """Start Kafka consumer"""
        self.consumer = AIOKafkaConsumer(
            *self.topics,
            bootstrap_servers=settings.kafka_bootstrap_servers,
            group_id=self.group_id,
            value_deserializer=lambda m: json.loads(m.decode('utf-8')),
            auto_offset_reset='earliest',  # Start from beginning for replayability
            enable_auto_commit=True
        )
        await self.consumer.start()
        logger.info(f"Kafka consumer started for topics: {self.topics}")

    async def stop(self):
        """Stop Kafka consumer"""
        if self.consumer:
            await self.consumer.stop()
            logger.info("Kafka consumer stopped")

    async def consume(self, handler: Callable):
        """
        Consume messages and handle them
        """
        try:
            async for message in self.consumer:
                event = message.value
                event_id = event.get("event_id")

                # Avoid duplicate processing
                if event_id in self.processed_event_ids:
                    logger.debug(f"Skipping duplicate event: {event_id}")
                    continue

                try:
                    await handler(event)
                    self.processed_event_ids.add(event_id)
                    logger.info(f"Processed event: {event_id}")
                except Exception as e:
                    logger.error(f"Error processing event {event_id}: {e}")

        except Exception as e:
            logger.error(f"Consumer error: {e}")
            raise
