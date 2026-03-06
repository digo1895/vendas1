import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import BadRequestError, NotFoundError
from app.core.redis import get_redis
from app.models.bot_session import BotSession
from app.schemas.bot import BotStatusResponse


async def get_bot_status(db: AsyncSession, user_id: uuid.UUID) -> BotStatusResponse:
    r = get_redis()
    status = await r.get(f"bot:status:{user_id}") or "stopped"

    if status == "running":
        result = await db.execute(
            select(BotSession)
            .where(BotSession.user_id == user_id, BotSession.status == "running")
            .order_by(BotSession.created_at.desc())
            .limit(1)
        )
        session = result.scalar_one_or_none()
        if session:
            return BotStatusResponse(
                status="running",
                session_id=session.id,
                started_at=session.started_at,
                trades_count=session.trades_count,
                total_pnl=float(session.total_pnl),
            )

    return BotStatusResponse(status=status)


async def start_bot(db: AsyncSession, user_id: uuid.UUID) -> BotStatusResponse:
    r = get_redis()

    # Check if already running
    current = await r.get(f"bot:status:{user_id}")
    if current == "running":
        raise BadRequestError("Bot is already running")

    # Acquire lock
    lock_acquired = await r.set(f"lock:engine:{user_id}", "1", ex=30, nx=True)
    if not lock_acquired:
        raise BadRequestError("Bot is starting, please wait")

    try:
        # Create session
        session = BotSession(
            user_id=user_id,
            status="running",
            started_at=datetime.now(timezone.utc),
        )
        db.add(session)
        await db.flush()

        # Update Redis status
        await r.set(f"bot:status:{user_id}", "running")

        # TODO: Enqueue trading engine start via ARQ
        # await arq_redis.enqueue_job("start_trading_engine", user_id=str(user_id), session_id=str(session.id))

        return BotStatusResponse(
            status="running",
            session_id=session.id,
            started_at=session.started_at,
        )
    finally:
        await r.delete(f"lock:engine:{user_id}")


async def stop_bot(db: AsyncSession, user_id: uuid.UUID, reason: str = "user_stopped") -> BotStatusResponse:
    r = get_redis()

    current = await r.get(f"bot:status:{user_id}")
    if current != "running":
        raise BadRequestError("Bot is not running")

    # Find active session
    result = await db.execute(
        select(BotSession)
        .where(BotSession.user_id == user_id, BotSession.status == "running")
        .order_by(BotSession.created_at.desc())
        .limit(1)
    )
    session = result.scalar_one_or_none()

    if session:
        session.status = "stopped"
        session.stopped_at = datetime.now(timezone.utc)
        session.stop_reason = reason

    await r.set(f"bot:status:{user_id}", "stopped")

    # TODO: Signal trading engine to stop via ARQ
    # await arq_redis.enqueue_job("stop_trading_engine", user_id=str(user_id))

    return BotStatusResponse(status="stopped")
