import time

from app.core.redis import get_redis


class BinanceRateLimiter:
    """Token-bucket rate limiter for Binance API calls, backed by Redis."""

    MAX_WEIGHT = 2400
    WINDOW_SECONDS = 60

    def __init__(self, user_id: str):
        self.user_id = user_id
        self.key = f"ratelimit:binance:{user_id}"

    async def acquire(self, weight: int = 1) -> bool:
        """Try to acquire request weight. Returns True if allowed."""
        r = get_redis()
        current = await r.get(self.key)
        current_weight = int(current) if current else 0

        if current_weight + weight > self.MAX_WEIGHT:
            return False

        pipe = r.pipeline()
        pipe.incrby(self.key, weight)
        pipe.expire(self.key, self.WINDOW_SECONDS)
        await pipe.execute()
        return True

    async def get_remaining(self) -> int:
        """Get remaining weight budget."""
        r = get_redis()
        current = await r.get(self.key)
        return self.MAX_WEIGHT - (int(current) if current else 0)
