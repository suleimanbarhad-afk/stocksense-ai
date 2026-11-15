"""Yahoo Finance provider implementation."""
import logging

import pandas as pd
import yfinance as yf

from app.core.exceptions import ProviderError
from app.domain.data.providers.base import MarketDataProvider

logger = logging.getLogger("app")


class YFinanceProvider:
    name = "yfinance"

    def fetch(
        self, symbol: str, period: str = "5y", interval: str = "1d"
    ) -> pd.DataFrame:
        symbol = symbol.upper().strip()
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval=interval, auto_adjust=False)
        except Exception as exc:
            raise ProviderError(f"Yahoo Finance request failed for {symbol}: {exc}") from exc

        if df is None or df.empty:
            raise ProviderError(f"No data returned for symbol '{symbol}'.")

        # Normalize column names
        df.columns = [str(c).lower().replace(" ", "_") for c in df.columns]

        # Ensure the timestamp is timezone-aware UTC
        if df.index.tz is None:
            df.index = df.index.tz_localize("UTC")
        else:
            df.index = df.index.tz_convert("UTC")
        df.index.name = "timestamp"

        required = ["open", "high", "low", "close", "volume"]
        missing = [c for c in required if c not in df.columns]
        if missing:
            raise ProviderError(f"Provider returned missing columns: {missing}")

        if "adj_close" not in df.columns:
            df["adj_close"] = df["close"]

        return df[["open", "high", "low", "close", "adj_close", "volume"]]