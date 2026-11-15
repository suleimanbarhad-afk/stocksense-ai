"""Historical price OHLCV ORM model."""
import uuid
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class HistoricalPrice(Base):
    __tablename__ = "historical_prices"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    stock_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False
    )
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    interval: Mapped[str] = mapped_column(String(8), default="1d", nullable=False)

    open: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)
    high: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)
    low: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)
    close: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)
    adj_close: Mapped[Decimal | None] = mapped_column(Numeric(18, 6), nullable=True)
    volume: Mapped[int] = mapped_column(nullable=False)

    source: Mapped[str] = mapped_column(String(32), default="yfinance")
    ingested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    stock: Mapped["Stock"] = relationship(back_populates="prices")

    __table_args__ = (
        # Prevent duplicate rows for the same stock + timestamp + interval
        UniqueConstraint("stock_id", "timestamp", "interval", name="uq_price_key"),
        # Fast "latest N bars for a stock" query
        Index("ix_price_stock_ts", "stock_id", "timestamp"),
    )

    def __repr__(self) -> str:
        return f"<Price {self.stock_id} {self.timestamp.date()}>"