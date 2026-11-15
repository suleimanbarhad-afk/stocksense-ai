"""Assemble the full feature matrix from a cleaned OHLCV DataFrame.

CONTRACT: Every feature at timestamp t uses ONLY data from index <= t.
"""
import logging
from dataclasses import dataclass

import numpy as np
import pandas as pd

from app.core.exceptions import InsufficientDataError
from app.domain.features import indicators as ind

logger = logging.getLogger("app")

FEATURE_SET_VERSION = "v1.0.0"


@dataclass
class FeatureMatrix:
    features: pd.DataFrame  # One column per feature, indexed by timestamp
    close: pd.Series        # Target source (the adjusted close)
    version: str = FEATURE_SET_VERSION


class FeatureBuilder:
    """Build the full feature matrix from OHLCV."""

    #: Rows dropped at the start due to insufficient lookback (SMA-200 etc.)
    REQUIRED_HISTORY = 200

    def build(self, df: pd.DataFrame) -> FeatureMatrix:
        if len(df) < self.REQUIRED_HISTORY + 10:
            raise InsufficientDataError(
                f"Need >= {self.REQUIRED_HISTORY + 10} bars to compute features "
                f"(got {len(df)})."
            )
        if not df.index.is_monotonic_increasing:
            df = df.sort_index()

        close = df["close"].astype(float)
        high = df["high"].astype(float)
        low = df["low"].astype(float)
        volume = df["volume"].astype(float)

        feat = pd.DataFrame(index=df.index)

        # --- Trend ---
        feat["sma_20"] = ind.sma(close, 20)
        feat["sma_50"] = ind.sma(close, 50)
        feat["sma_200"] = ind.sma(close, 200)
        feat["ema_12"] = ind.ema(close, 12)
        feat["ema_26"] = ind.ema(close, 26)
        macd_df = ind.macd(close)
        feat["macd"] = macd_df["macd"]
        feat["macd_signal"] = macd_df["macd_signal"]
        feat["macd_hist"] = macd_df["macd_hist"]

        # --- Momentum ---
        feat["rsi_14"] = ind.rsi(close, 14)
        stoch = ind.stochastic(high, low, close)
        feat["stoch_k"] = stoch["stoch_k"]
        feat["stoch_d"] = stoch["stoch_d"]
        feat["roc_10"] = ind.rate_of_change(close, 10)

        # --- Volatility ---
        bb = ind.bollinger_bands(close, 20, 2.0)
        feat["bb_upper"] = bb["bb_upper"]
        feat["bb_middle"] = bb["bb_middle"]
        feat["bb_lower"] = bb["bb_lower"]
        feat["bb_width"] = bb["bb_width"]
        feat["bb_percent_b"] = bb["bb_percent_b"]
        feat["atr_14"] = ind.atr(high, low, close, 14)
        feat["rolling_std_20"] = ind.rolling_std(close, 20)

        # --- Volume ---
        feat["volume_ma_20"] = ind.sma(volume, 20)
        feat["obv"] = ind.on_balance_volume(close, volume)
        feat["volume_change_pct"] = volume.pct_change() * 100

        # --- Statistical ---
        feat["daily_return"] = close.pct_change()
        feat["log_return"] = np.log(close / close.shift(1))
        feat["rolling_mean_20"] = close.rolling(20, min_periods=20).mean()
        feat["rolling_var_20"] = close.rolling(20, min_periods=20).var()

        # --- Lag features (these are the canonical "past-only" features) ---
        for lag in (1, 2, 3, 5, 10):
            feat[f"lag_close_{lag}"] = close.shift(lag)
            feat[f"lag_return_{lag}"] = close.pct_change().shift(lag)

        # --- Price normalization (z-score of close vs its own past) ---
        rolling_mean = close.rolling(20, min_periods=20).mean()
        rolling_std = close.rolling(20, min_periods=20).std()
        feat["close_zscore_20"] = (close - rolling_mean) / rolling_std.replace(0, np.nan)

        # --- Cleanup: drop warmup rows with NaN, drop infinite values ---
        feat = feat.replace([np.inf, -np.inf], np.nan)
        valid_mask = feat.notna().all(axis=1)
        feat = feat.loc[valid_mask]

        if len(feat) < 50:
            raise InsufficientDataError(
                f"After warmup, only {len(feat)} rows remain (need >= 50)."
            )

        logger.info(
            "features_built",
            extra={
                "rows": len(feat),
                "features": len(feat.columns),
                "version": FEATURE_SET_VERSION,
            },
        )
        return FeatureMatrix(features=feat, close=close.loc[feat.index])