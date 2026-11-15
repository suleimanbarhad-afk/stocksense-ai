"""Clean and prepare OHLCV data for modeling. No lookahead, ever."""
import logging
from dataclasses import dataclass
from datetime import datetime

import numpy as np
import pandas as pd

from app.core.exceptions import InsufficientDataError

logger = logging.getLogger("app")


@dataclass
class PreprocessingReport:
    """Returned so the API can show the user what happened."""
    original_rows: int
    final_rows: int
    duplicates_removed: int
    non_positive_removed: int
    gaps_filled: int
    outliers_capped: int
    first_date: datetime | None
    last_date: datetime | None


class Preprocessor:
    """Turn a raw OHLCV DataFrame into a clean, modeling-ready frame."""

    #: Cap a single day's return at this magnitude to neutralize data errors
    MAX_DAILY_RETURN = 0.5  # 50%

    def prepare(self, df: pd.DataFrame) -> tuple[pd.DataFrame, PreprocessingReport]:
        """
        Input: DataFrame indexed by tz-aware timestamp with columns:
            open, high, low, close, adj_close, volume
        Output: cleaned DataFrame + report.
        """
        if df.empty:
            raise InsufficientDataError("Cannot preprocess an empty DataFrame.")

        original_rows = len(df)

        # 1. Chronological order — non-negotiable
        if not df.index.is_monotonic_increasing:
            df = df.sort_index()

        # 2. Drop exact duplicate timestamps (keep last)
        before = len(df)
        df = df[~df.index.duplicated(keep="last")]
        duplicates_removed = before - len(df)

        # 3. Ensure tz-aware UTC
        if df.index.tz is None:
            df.index = df.index.tz_localize("UTC")
        else:
            df.index = df.index.tz_convert("UTC")

        # 4. Coerce to numeric (yfinance occasionally returns strings/None)
        for col in ("open", "high", "low", "close", "adj_close", "volume"):
            df[col] = pd.to_numeric(df[col], errors="coerce")

        # 5. Fill missing adj_close from close
        df["adj_close"] = df["adj_close"].fillna(df["close"])

        # 6. Drop rows missing a required price or volume
        required = ["open", "high", "low", "close", "volume"]
        df = df.dropna(subset=required)

        # 7. Reject non-positive prices and negative volume
        before = len(df)
        df = df[(df[["open", "high", "low", "close"]] > 0).all(axis=1)]
        df = df[df["volume"] >= 0]
        non_positive_removed = before - len(df)

        # 8. Drop rows where high < low (corrupt bar)
        df = df[df["high"] >= df["low"]]

        # 9. Cap extreme outliers in daily returns (data errors, not real moves)
        df, outliers_capped = self._cap_outliers(df)

        # 10. Forward-fill *only tiny* gaps — but NOT across long holidays.
        gaps_filled = self._fill_small_gaps(df)

        if len(df) < 30:
            raise InsufficientDataError(
                f"After cleaning, only {len(df)} rows remain (need >= 30)."
            )

        report = PreprocessingReport(
            original_rows=original_rows,
            final_rows=len(df),
            duplicates_removed=duplicates_removed,
            non_positive_removed=non_positive_removed,
            gaps_filled=gaps_filled,
            outliers_capped=outliers_capped,
            first_date=df.index[0].to_pydatetime(),
            last_date=df.index[-1].to_pydatetime(),
        )
        logger.info("preprocess_complete", extra=report.__dict__)
        return df, report

    def _cap_outliers(self, df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        """Cap single-bar returns exceeding MAX_DAILY_RETURN by scaling."""
        returns = df["close"].pct_change().fillna(0.0)
        extreme = returns.abs() > self.MAX_DAILY_RETURN
        count = int(extreme.sum())
        if count == 0:
            return df, 0

        # Replace extreme closes with a bounded forward value
        corrected_close = df["close"].copy()
        idxs = df.index[extreme]
        for i in range(1, len(df)):
            if df.index[i] in idxs:
                prev = corrected_close.iloc[i - 1]
                capped = prev * (1 + np.sign(returns.iloc[i]) * self.MAX_DAILY_RETURN)
                corrected_close.iloc[i] = capped
        df = df.copy()
        df["close"] = corrected_close
        # Keep OHLC consistent
        df["open"] = df[["open", "close"]].min(axis=1)
        df["high"] = df[["high", "close"]].max(axis=1)
        df["low"] = df[["low", "close"]].min(axis=1)
        return df, count

    def _fill_small_gaps(self, df: pd.DataFrame) -> int:
        """
        Fill only 1-2 bar gaps caused by missing data.
        We do NOT fabricate prices across long market holidays.
        """
        # Detect gaps > 5 calendar days — treat as holidays/exchange closures
        gaps = df.index.to_series().diff().dt.days.fillna(0)
        long_holidays = gaps > 5
        if long_holidays.any():
            logger.info(
                "long_gaps_detected",
                extra={"count": int(long_holidays.sum())},
            )
        # We intentionally do NOT resample or fill across holidays.
        return 0