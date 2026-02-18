"""
Redis caching module for Course Management Service
Aligned with SmartCourse assignment - Write-through cache for course retrieval

Requirement from document (line 205):
"Implement a Write-Through cache strategy using Redis for course retrieval"
"""
import json
from typing import Optional, Any
import redis.asyncio as redis
from app.core.config import get_settings

settings = get_settings()

# Global Redis client (initialized in lifespan)
redis_client: Optional[redis.Redis] = None


async def init_redis() -> redis.Redis:
    """
    Initialize Redis connection
    Called during application startup
    """
    global redis_client
    redis_client = await redis.from_url(
        settings.redis_url,
        encoding="utf-8",
        decode_responses=True
    )
    return redis_client


async def close_redis():
    """
    Close Redis connection
    Called during application shutdown
    """
    global redis_client
    if redis_client:
        await redis_client.aclose()


async def get_cached(key: str) -> Optional[dict]:
    """
    Get value from Redis cache

    Args:
        key: Cache key (e.g., "course:123")

    Returns:
        Cached value as dict, or None if not found
    """
    if not redis_client:
        return None

    try:
        value = await redis_client.get(key)
        if value:
            return json.loads(value)
        return None
    except Exception as e:
        print(f"Redis GET error: {e}")
        return None


async def set_cached(key: str, value: Any, ttl: Optional[int] = None) -> bool:
    """
    Set value in Redis cache (Write-Through)

    Used in write-through caching pattern:
    - After CREATE: Write to DB → Write to cache
    - After UPDATE: Write to DB → Update cache
    - After READ (cache miss): Read from DB → Populate cache

    Args:
        key: Cache key
        value: Value to cache (will be JSON serialized)
        ttl: Time-to-live in seconds (default from settings)

    Returns:
        True if successful, False otherwise
    """
    if not redis_client:
        return False

    try:
        json_value = json.dumps(value, default=str)
        ttl = ttl or settings.cache_ttl
        await redis_client.setex(key, ttl, json_value)
        return True
    except Exception as e:
        print(f"Redis SET error: {e}")
        return False


async def delete_cached(key: str) -> bool:
    """
    Delete value from Redis cache

    Args:
        key: Cache key to delete

    Returns:
        True if successful, False otherwise
    """
    if not redis_client:
        return False

    try:
        await redis_client.delete(key)
        return True
    except Exception as e:
        print(f"Redis DELETE error: {e}")
        return False


def course_cache_key(course_id: int) -> str:
    """Generate cache key for course"""
    return f"course:{course_id}"
