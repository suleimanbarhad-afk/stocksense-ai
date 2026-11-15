"""Descriptive statistics and analytics for a stock's history."""
import numpy as np
import pandas as pd

from app.core.exceptions import InsufficientDataError


class EDAService:
    """Compute summary statistics without modifying the DataFrame."""

    def summary(self, df: pd.DataFrame) -> dict:
        if len(df) < 2:
            raise InsufficientDataError("Need at least 2 rows for EDA.")

        close = df["close"]
        returns = close.pct_change().dropna()
        log_returns = np.log(close / close.shift(1)).dropna()

        # Annualized volatility (252 trading days)
        annual_vol = float(returns.std() * np.sqrt(252)) if len(returns) > 1 else 0.0
        # Sharpe (assume 0% risk-free for simplicity)
        sharpe = (
            float(returns.mean() / returns.std() * np.sqrt(252))
            if returns.std() > 0
            else 0.0
        )

        # Max drawdown
        cum = close / close.cummax() - 1
        max_dd = float(cum.min())

        return {
            "rows": int(len(df)),
            "first_date": df.index[0].isoformat(),
            "last_date": df.index[-1].isoformat(),
            "first_close": float(close.iloc[0]),
            "last_close": float(close.iloc[-1]),
            "total_return_pct": float(
                (close.iloc[-1] / close.iloc[0] - 1) * 100
            ),
            "price_stats": {
                "mean": float(close.mean()),
                "median": float(close.median()),
                "std": float(close.std()),
                "min": float(close.min()),
                "max": float(close.max()),
            },
            "returns_stats": {
                "mean_daily": float(returns.mean()),
                "std_daily": float(returns.std()),
                "annualized_volatility": annual_vol,
                "sharpe_ratio": sharpe,
                "max_drawdown": max_dd,
                "positive_days_pct": float((returns > 0).mean() * 100),
            },
            "volume_stats": {
                "mean": float(df["volume"].mean()),
                "median": float(df["volume"].median()),
                "max": int(df["volume"].max()),
            },
            "distribution": {
                "kurtosis": float(returns.kurtosis()),
                "skewness": float(returns.skew()),
                "log_returns_std": float(log_returns.std()),
            },
        }

    def rolling(self, df: pd.DataFrame, window: int = 20) -> dict:
        """Rolling statistics for charting."""
        close = df["close"]
        ret = close.pct_change()
        roll_mean = ret.rolling(window).mean().dropna()
        roll_std = ret.rolling(window).std().dropna()

        return {
            "window": window,
            "rolling_mean": [
                {"date": idx.isoformat(), "value": float(v)}
                for idx, v in roll_mean.iloc[-200:].items()
            ],
            "rolling_std": [
                {"date": idx.isoformat(), "value": float(v)}
                for idx, v in roll_std.iloc[-200:].items()
            ],
        }