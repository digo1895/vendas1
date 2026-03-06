import uuid
from datetime import datetime

from pydantic import BaseModel


class BotStatusResponse(BaseModel):
    status: str  # running, stopped, error
    session_id: uuid.UUID | None = None
    started_at: datetime | None = None
    trades_count: int = 0
    total_pnl: float = 0
    error_message: str | None = None


class BotSessionResponse(BaseModel):
    id: uuid.UUID
    status: str
    started_at: datetime | None
    stopped_at: datetime | None
    stop_reason: str | None
    trades_count: int
    total_pnl: float
    created_at: datetime

    model_config = {"from_attributes": True}
