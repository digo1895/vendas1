import uuid
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.trade import Trade
from app.schemas.trade import TradeListResponse, TradeResponse


async def get_trades(
    db: AsyncSession,
    user_id: uuid.UUID,
    symbol: str | None = None,
    from_date: datetime | None = None,
    to_date: datetime | None = None,
    page: int = 1,
    limit: int = 20,
) -> TradeListResponse:
    query = select(Trade).where(Trade.user_id == user_id)
    count_query = select(func.count(Trade.id)).where(Trade.user_id == user_id)

    if symbol:
        query = query.where(Trade.symbol == symbol)
        count_query = count_query.where(Trade.symbol == symbol)
    if from_date:
        query = query.where(Trade.created_at >= from_date)
        count_query = count_query.where(Trade.created_at >= from_date)
    if to_date:
        query = query.where(Trade.created_at <= to_date)
        count_query = count_query.where(Trade.created_at <= to_date)

    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    offset = (page - 1) * limit
    query = query.order_by(Trade.created_at.desc()).offset(offset).limit(limit)
    result = await db.execute(query)
    trades = result.scalars().all()

    return TradeListResponse(
        trades=[TradeResponse.model_validate(t) for t in trades],
        total=total,
        page=page,
        limit=limit,
    )
