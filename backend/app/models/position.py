import uuid

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UUIDMixin


class Position(UUIDMixin, Base):
    __tablename__ = "positions"
    __table_args__ = (UniqueConstraint("user_id", "symbol", "side", name="uq_positions_user_symbol_side"),)

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    symbol: Mapped[str] = mapped_column(String(20), nullable=False)
    side: Mapped[str] = mapped_column(String(5), nullable=False)  # LONG or SHORT
    entry_price: Mapped[float] = mapped_column(Numeric(20, 8), nullable=False)
    quantity: Mapped[float] = mapped_column(Numeric(20, 8), nullable=False)
    leverage: Mapped[int] = mapped_column(Integer, nullable=False)
    unrealized_pnl: Mapped[float] = mapped_column(Numeric(20, 8), default=0)
    liquidation_price: Mapped[float | None] = mapped_column(Numeric(20, 8))
    stop_loss_price: Mapped[float | None] = mapped_column(Numeric(20, 8))
    take_profit_price: Mapped[float | None] = mapped_column(Numeric(20, 8))
    margin_type: Mapped[str] = mapped_column(String(10), default="ISOLATED")
    opened_at = mapped_column(DateTime(timezone=True), server_default="now()")
    updated_at = mapped_column(DateTime(timezone=True), server_default="now()")

    user = relationship("User", back_populates="positions")
