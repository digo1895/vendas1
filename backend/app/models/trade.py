import uuid

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UUIDMixin


class Trade(UUIDMixin, Base):
    __tablename__ = "trades"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    bot_session_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("bot_sessions.id"), index=True
    )

    # Order identification
    binance_order_id: Mapped[int | None] = mapped_column(BigInteger)
    symbol: Mapped[str] = mapped_column(String(20), nullable=False)
    side: Mapped[str] = mapped_column(String(5), nullable=False)  # BUY or SELL
    trade_type: Mapped[str] = mapped_column(String(10), nullable=False)  # OPEN or CLOSE

    # Execution details
    entry_price: Mapped[float | None] = mapped_column(Numeric(20, 8))
    exit_price: Mapped[float | None] = mapped_column(Numeric(20, 8))
    quantity: Mapped[float] = mapped_column(Numeric(20, 8), nullable=False)
    leverage: Mapped[int] = mapped_column(Integer, nullable=False)

    # Financial result
    realized_pnl: Mapped[float | None] = mapped_column(Numeric(20, 8))
    commission: Mapped[float] = mapped_column(Numeric(20, 8), default=0)

    # Metadata
    strategy: Mapped[str] = mapped_column(String(50), default="scalping")
    signal_reason: Mapped[str | None] = mapped_column(Text)
    entry_time = mapped_column(DateTime(timezone=True))
    exit_time = mapped_column(DateTime(timezone=True))
    duration_seconds: Mapped[int | None] = mapped_column(Integer)
    created_at = mapped_column(DateTime(timezone=True), server_default="now()")

    user = relationship("User", back_populates="trades")
    bot_session = relationship("BotSession", back_populates="trades")
