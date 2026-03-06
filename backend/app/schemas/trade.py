import uuid
from datetime import datetime

from pydantic import BaseModel


class TradeResponse(BaseModel):
    id: uuid.UUID
    symbol: str
    side: str
    trade_type: str
    entry_price: float | None
    exit_price: float | None
    quantity: float
    leverage: int
    realized_pnl: float | None
    commission: float
    strategy: str
    signal_reason: str | None
    entry_time: datetime | None
    exit_time: datetime | None
    duration_seconds: int | None
    created_at: datetime

    model_config = {"from_attributes": True}


class TradeListResponse(BaseModel):
    trades: list[TradeResponse]
    total: int
    page: int
    limit: int
