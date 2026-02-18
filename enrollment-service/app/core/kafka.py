"""
Kafka Producer for Enrollment Service
"""
from typing import Optional
from aiokafka import AIOKafkaProducer
import logging
from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

# Global Kafka producer instance
kafka_producer: Optional[AIOKafkaProducer] = None


async def init_kafka_producer() -> AIOKafkaProducer:
    """
    Initialize Kafka producer
    Called during application startup

    """
    global kafka_producer

    try:
        kafka_producer = AIOKafkaProducer(
            bootstrap_servers=settings.kafka_bootstrap_servers,
            # Each message gets unique key for idempotency
            compression_type='gzip',
            # Messages persist on broker
            acks='all',  # Wait for all replicas
            max_request_size=1048576,  # 1MB max message size
        )

        await kafka_producer.start()
        logger.info(f"Kafka producer connected to {settings.kafka_bootstrap_servers}")
        return kafka_producer

    except Exception as e:
        logger.error(f"Failed to initialize Kafka producer: {e}")
        raise


async def close_kafka_producer():
    """
    Close Kafka producer connection
    Called during application shutdown
    """
    global kafka_producer
    if kafka_producer:
        await kafka_producer.stop()
        kafka_producer = None
        logger.info("Kafka producer closed")


def get_kafka_producer() -> Optional[AIOKafkaProducer]:
    """Get the global Kafka producer instance"""
    return kafka_producer
