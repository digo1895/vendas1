from datetime import date

import redis.asyncio as redis

from app.core.redis import get_redis


class DrawdownGuard:
    """Circuit breaker that stops trading when daily drawdown exceeds threshold."""

    def __init__(self, user_id: str, max_drawdown_pct: float, initial_balance: float):
        self.user_id = user_id
        self.max_drawdown_pct = max_drawdown_pct
        self.initial_balance = initial_balance
        self.max_loss = initial_balance * (max_drawdown_pct / 100)

    async def record_pnl(self, pnl: float) -> None:
        """Record a trade PnL to the daily accumulator."""
        r = get_redis()
        key = f"pnl:daily:{self.user_id}:{date.today().isoformat()}"
        await r.incrbyfloat(key, pnl)
        await r.expire(key, 86400 * 2)  # TTL: 2 days

    async def get_daily_pnl(self) -> float:
        """Get accumulated PnL for today."""
        r = get_redis()
        key = f"pnl:daily:{self.user_id}:{date.today().isoformat()}"
        value = await r.get(key)
        return float(value) if value else 0.0

    async def is_breached(self) -> bool:
        """Check if daily drawdown limit has been breached."""
        daily_pnl = await self.get_daily_pnl()
        return daily_pnl <= -self.max_loss
