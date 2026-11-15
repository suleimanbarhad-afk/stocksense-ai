"""Build regression/classification targets with strict no-leakage guards."""
import pandas as pd

from app.core.exceptions import ValidationError


def make_regression_target(
    close: pd.Series, horizon: int = 1
) -> pd.Series:
    """
    Predict the FUTURE price at t + horizon.
    Rows where the future is unknown are DROPPED (never zero-filled).
    """
    if horizon < 1:
        raise ValidationError("Horizon must be >= 1.")
    return close.shift(-horizon).dropna()


def make_return_target(close: pd.Series, horizon: int = 1) -> pd.Series:
    """Predict the future percentage return."""
    if horizon < 1:
        raise ValidationError("Horizon must be >= 1.")
    future = close.shift(-horizon)
    return ((future / close) - 1).dropna()


def make_direction_target(close: pd.Series, horizon: int = 1) -> pd.Series:
    """Predict UP (1) / DOWN (0). Rows where the future is unknown are dropped."""
    ret = make_return_target(close, horizon)
    return (ret > 0).astype(int)