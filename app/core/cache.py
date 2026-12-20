
import json
import redis

from app.core.config import REDIS_URL, CACHE_TTL

redis_client = redis.Redis.from_url(
    REDIS_URL,
    decode_responses=True
)


def get_cache(key: str):
    """Get a cached JSON value."""
    value = redis_client.get(key)

    if value is None:
        return None

    return json.loads(value)


def set_cache(key: str, value, ttl: int = CACHE_TTL):
    """Store a JSON value with an expiry time."""
    redis_client.setex(
        key,
        ttl,
        json.dumps(value, default=str)
    )


def delete_cache(key: str):
    """Delete one cached value."""
    redis_client.delete(key)


def delete_cache_pattern(pattern: str):
    """Delete cached values matching a pattern."""
    keys = redis_client.scan_iter(match=pattern)

    for key in keys:
        redis_client.delete(key)


def clear_cache():
    """Clear only the application's selected Redis database."""
    redis_client.flushdb()

