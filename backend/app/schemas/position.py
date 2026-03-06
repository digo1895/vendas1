import uuid
from datetime import datetime

from pydantic import BaseModel


class PositionResponse(BaseModel):
    id: uuid.UUID
    symbol: str
    side: str
    entry_price: float
    quantity: float
    leverage: int
    unrealized_pnl: float
    liquidation_price: float | None
    stop_loss_price: float | None
    take_profit_price: float | None
    margin_type: str
    opened_at: datetime

    model_config = {"from_attributes": True}
