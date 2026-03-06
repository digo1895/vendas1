import uuid

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class BotSession(UUIDMixin, Base):
    __tablename__ = "bot_sessions"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    status: Mapped[str] = mapped_column(String(20), default="stopped")  # running, stopped, error
    started_at = mapped_column(DateTime(timezone=True))
    stopped_at = mapped_column(DateTime(timezone=True))
    stop_reason: Mapped[str | None] = mapped_column(String(100))
    trades_count: Mapped[int] = mapped_column(Integer, default=0)
    total_pnl: Mapped[float] = mapped_column(Numeric(20, 8), default=0)
    error_message: Mapped[str | None] = mapped_column(Text)
    created_at = mapped_column(DateTime(timezone=True), server_default="now()")

    user = relationship("User", back_populates="bot_sessions")
    trades = relationship("Trade", back_populates="bot_session")
