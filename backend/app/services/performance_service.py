import uuid
from datetime import datetime, timedelta, timezone

import numpy as np
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.trade import Trade
from app.schemas.performance import DailyPnl, EquityPoint, PerformanceSummary


async def get_summary(db: AsyncSession, user_id: uuid.UUID) -> PerformanceSummary:
    result = await db.execute(
        select(Trade).where(Trade.user_id == user_id, Trade.trade_type == "CLOSE")
    )
    trades = result.scalars().all()

    if not trades:
        return PerformanceSummary(
            total_pnl=0, total_trades=0, winning_trades=0, losing_trades=0,
            win_rate=0, profit_factor=0, sharpe_ratio=None, max_drawdown=0,
            avg_trade_duration_seconds=None, best_trade_pnl=None, worst_trade_pnl=None,
        )

    pnls = [float(t.realized_pnl or 0) for t in trades]
    winning = [p for p in pnls if p > 0]
    losing = [p for p in pnls if p <= 0]
    durations = [t.duration_seconds for t in trades if t.duration_seconds]

    total_win = sum(winning) if winning else 0
    total_loss = abs(sum(losing)) if losing else 0
    profit_factor = total_win / total_loss if total_loss > 0 else float("inf") if total_win > 0 else 0

    # Sharpe ratio (annualized, assuming daily returns)
    sharpe = None
    if len(pnls) > 1:
        arr = np.array(pnls)
        if arr.std() > 0:
            sharpe = float((arr.mean() / arr.std()) * np.sqrt(252))

    # Max drawdown
    cumulative = np.cumsum(pnls)
    running_max = np.maximum.accumulate(cumulative)
    drawdowns = running_max - cumulative
    max_dd = float(drawdowns.max()) if len(drawdowns) > 0 else 0

    return PerformanceSummary(
        total_pnl=sum(pnls),
        total_trades=len(trades),
        winning_trades=len(winning),
        losing_trades=len(losing),
        win_rate=len(winning) / len(trades) * 100 if trades else 0,
        profit_factor=round(profit_factor, 2),
        sharpe_ratio=round(sharpe, 2) if sharpe else None,
        max_drawdown=round(max_dd, 2),
        avg_trade_duration_seconds=sum(durations) / len(durations) if durations else None,
        best_trade_pnl=max(pnls) if pnls else None,
        worst_trade_pnl=min(pnls) if pnls else None,
    )


async def get_equity_curve(
    db: AsyncSession, user_id: uuid.UUID, period: str = "30d"
) -> list[EquityPoint]:
    days_map = {"7d": 7, "30d": 30, "90d": 90, "all": 3650}
    days = days_map.get(period, 30)
    since = datetime.now(timezone.utc) - timedelta(days=days)

    result = await db.execute(
        select(Trade)
        .where(Trade.user_id == user_id, Trade.trade_type == "CLOSE", Trade.created_at >= since)
        .order_by(Trade.created_at)
    )
    trades = result.scalars().all()

    points = []
    cumulative = 0.0
    for trade in trades:
        cumulative += float(trade.realized_pnl or 0)
        points.append(EquityPoint(timestamp=trade.created_at, equity=cumulative))

    return points


async def get_daily_pnl(
    db: AsyncSession, user_id: uuid.UUID, from_date: str | None = None, to_date: str | None = None
) -> list[DailyPnl]:
    query = select(
        func.date(Trade.created_at).label("date"),
        func.sum(Trade.realized_pnl).label("pnl"),
        func.count(Trade.id).label("count"),
    ).where(
        Trade.user_id == user_id, Trade.trade_type == "CLOSE"
    ).group_by(func.date(Trade.created_at)).order_by(func.date(Trade.created_at))

    result = await db.execute(query)
    rows = result.all()

    return [DailyPnl(date=str(r.date), pnl=float(r.pnl or 0), trades_count=r.count) for r in rows]
