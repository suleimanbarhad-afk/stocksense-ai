"""Abstract market-data provider interface."""
from typing import Protocol

import pandas as pd


class MarketDataProvider(Protocol):
    """Every data provider must return a normalized OHLCV DataFrame."""

    name: str

    def fetch(
        self,
        symbol: str,
        period: str = "5y",
        interval: str = "1d",
    ) -> pd.DataFrame:
        """
        Return a pandas DataFrame indexed by UTC timestamp with columns:
        ['open', 'high', 'low', 'close', 'adj_close', 'volume']
        """
        ...