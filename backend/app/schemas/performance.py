from datetime import datetime

from pydantic import BaseModel


class PerformanceSummary(BaseModel):
    total_pnl: float
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    profit_factor: float
    sharpe_ratio: float | None
    max_drawdown: float
    avg_trade_duration_seconds: float | None
    best_trade_pnl: float | None
    worst_trade_pnl: float | None


class EquityPoint(BaseModel):
    timestamp: datetime
    equity: float


class DailyPnl(BaseModel):
    date: str
    pnl: float
    trades_count: int
