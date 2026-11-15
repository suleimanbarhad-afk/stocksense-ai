"""Fetch, validate, and persist historical prices."""
import logging
from datetime import timezone
from decimal import Decimal

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import InsufficientDataError, ValidationError
from app.db.models import HistoricalPrice, Stock
from app.domain.data.providers.yfinance_provider import YFinanceProvider

logger = logging.getLogger("app")


class DataIngestionService:
    def __init__(self, db: Session):
        self.db = db
        self.provider = YFinanceProvider()

    def _validate(self, df: pd.DataFrame, symbol: str) -> pd.DataFrame:
        if df.empty:
            raise InsufficientDataError(f"No rows returned for {symbol}.")
        if not df.index.is_monotonic_increasing:
            df = df.sort_index()
        # Reject rows with non-positive prices
        for col in ("open", "high", "low", "close"):
            df = df[df[col] > 0]
        # Drop duplicates on the timestamp index
        df = df[~df.index.duplicated(keep="last")]
        if len(df) < 30:
            raise InsufficientDataError(
                f"{symbol} returned only {len(df)} bars; need >= 30."
            )
        return df

    def _get_or_create_stock(self, symbol: str) -> Stock:
        stock = self.db.scalar(select(Stock).where(Stock.symbol == symbol))
        if stock is None:
            stock = Stock(symbol=symbol)
            self.db.add(stock)
            self.db.flush()
        return stock

    def ingest(self, symbol: str, period: str = "5y", interval: str = "1d") -> dict:
        symbol = symbol.upper().strip()
        if not symbol.isalnum():
            raise ValidationError(f"Invalid symbol: '{symbol}'")

        df = self.provider.fetch(symbol, period=period, interval=interval)
        df = self._validate(df, symbol)

        stock = self._get_or_create_stock(symbol)

        # Look up existing timestamps to skip duplicates
        existing: set = set(
            self.db.scalars(
                select(HistoricalPrice.timestamp).where(
                    HistoricalPrice.stock_id == stock.id
                )
            ).all()
        )

        inserted = 0
        for ts, row in df.iterrows():
            ts_utc = ts.to_pydatetime().astimezone(timezone.utc)
            if ts_utc in existing:
                continue
            self.db.add(
                HistoricalPrice(
                    stock_id=stock.id,
                    timestamp=ts_utc,
                    interval=interval,
                    open=Decimal(str(row["open"])),
                    high=Decimal(str(row["high"])),
                    low=Decimal(str(row["low"])),
                    close=Decimal(str(row["close"])),
                    adj_close=Decimal(str(row["adj_close"])),
                    volume=int(row["volume"]),
                    source=self.provider.name,
                )
            )
            inserted += 1

        self.db.commit()
        logger.info("ingest_complete", extra={"symbol": symbol, "rows": inserted})
        return {
            "symbol": symbol,
            "inserted": inserted,
            "total_bars": len(df),
        }