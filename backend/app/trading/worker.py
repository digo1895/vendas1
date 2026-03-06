import uuid

import structlog
from arq import cron
from arq.connections import RedisSettings

from app.config import settings

logger = structlog.get_logger()


async def start_trading_engine(ctx, user_id: str, session_id: str):
    """ARQ task to start a trading engine for a user."""
    from app.core.database import async_session
    from app.models.user_settings import UserSettings
    from app.services.api_key_service import get_decrypted_keys
    from app.trading.engine import TradingEngine
    from app.trading.execution.binance_client import BinanceClientWrapper

    uid = uuid.UUID(user_id)
    sid = uuid.UUID(session_id)

    async with async_session() as db:
        # Get API keys
        keys = await get_decrypted_keys(db, uid)
        if not keys:
            logger.error("No API keys found", user_id=user_id)
            return

        # Get settings
        from sqlalchemy import select
        result = await db.execute(select(UserSettings).where(UserSettings.user_id == uid))
        user_settings = result.scalar_one_or_none()

        settings_dict = {
            "max_leverage": user_settings.max_leverage if user_settings else 5,
            "stop_loss_pct": float(user_settings.stop_loss_pct) if user_settings else 1.0,
            "take_profit_pct": float(user_settings.take_profit_pct) if user_settings else 2.0,
            "max_drawdown_pct": float(user_settings.max_drawdown_pct) if user_settings else 10.0,
            "max_open_positions": user_settings.max_open_positions if user_settings else 3,
            "position_size_pct": float(user_settings.position_size_pct) if user_settings else 5.0,
            "trading_pairs": user_settings.trading_pairs if user_settings else ["BTCUSDT"],
            "cooldown_seconds": user_settings.cooldown_seconds if user_settings else 30,
        }

    # Create and start engine
    api_key, api_secret = keys
    binance = BinanceClientWrapper(api_key, api_secret)
    await binance.connect()

    engine = TradingEngine(uid, sid, binance, settings_dict)

    try:
        await engine.start()
    finally:
        await binance.disconnect()


async def stop_trading_engine(ctx, user_id: str):
    """ARQ task to stop a user's trading engine."""
    # The engine stop is signaled via Redis; the engine's main loop checks _stop_event
    from app.core.redis import get_redis
    r = get_redis()
    await r.set(f"bot:status:{user_id}", "stopping")
    logger.info("Stop signal sent", user_id=user_id)


class WorkerSettings:
    """ARQ worker settings."""
    functions = [start_trading_engine, stop_trading_engine]
    redis_settings = RedisSettings.from_dsn(settings.redis_url)
    max_jobs = 50
    job_timeout = 86400  # 24 hours (engines run continuously)
