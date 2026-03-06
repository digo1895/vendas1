import uuid

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Integer, Numeric, String
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class UserSettings(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "user_settings"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )

    # Risk parameters
    max_leverage: Mapped[int] = mapped_column(
        Integer, default=5, info={"description": "Max leverage (1-125)"}
    )
    stop_loss_pct: Mapped[float] = mapped_column(Numeric(5, 2), default=1.00)
    take_profit_pct: Mapped[float] = mapped_column(Numeric(5, 2), default=2.00)
    max_drawdown_pct: Mapped[float] = mapped_column(Numeric(5, 2), default=10.00)
    max_open_positions: Mapped[int] = mapped_column(Integer, default=3)
    position_size_pct: Mapped[float] = mapped_column(Numeric(5, 2), default=5.00)

    # Trading pairs
    trading_pairs: Mapped[list] = mapped_column(JSON, default=["BTCUSDT", "ETHUSDT"])

    # Bot preferences
    bot_auto_start: Mapped[bool] = mapped_column(Boolean, default=False)
    cooldown_seconds: Mapped[int] = mapped_column(Integer, default=30)

    __table_args__ = (
        CheckConstraint("max_leverage BETWEEN 1 AND 125", name="ck_max_leverage_range"),
    )

    user = relationship("User", back_populates="settings")
