from pydantic import BaseModel, field_validator

from app.config import settings as app_settings


class RiskSettingsUpdate(BaseModel):
    max_leverage: int | None = None
    stop_loss_pct: float | None = None
    take_profit_pct: float | None = None
    max_drawdown_pct: float | None = None
    max_open_positions: int | None = None
    position_size_pct: float | None = None
    cooldown_seconds: int | None = None

    @field_validator("max_leverage")
    @classmethod
    def validate_leverage(cls, v):
        if v is not None and (v < 1 or v > app_settings.max_leverage_cap):
            raise ValueError(f"Leverage must be between 1 and {app_settings.max_leverage_cap}")
        return v

    @field_validator("position_size_pct")
    @classmethod
    def validate_position_size(cls, v):
        if v is not None and (v < 1 or v > app_settings.max_position_size_pct_cap):
            raise ValueError(f"Position size must be between 1% and {app_settings.max_position_size_pct_cap}%")
        return v


class PairsSettingsUpdate(BaseModel):
    trading_pairs: list[str]


class UserSettingsResponse(BaseModel):
    max_leverage: int
    stop_loss_pct: float
    take_profit_pct: float
    max_drawdown_pct: float
    max_open_positions: int
    position_size_pct: float
    trading_pairs: list[str]
    bot_auto_start: bool
    cooldown_seconds: int

    model_config = {"from_attributes": True}
