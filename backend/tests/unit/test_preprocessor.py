"""Verify the preprocessor never fabricates or shifts data forward."""
import numpy as np
import pandas as pd
import pytest

from app.core.exceptions import InsufficientDataError
from app.domain.data.preprocessor import Preprocessor


def _make_df(n: int = 200, start: str = "2023-01-01") -> pd.DataFrame:
    idx = pd.date_range(start, periods=n, freq="D", tz="UTC")
    base = np.linspace(100, 120, n)
    return pd.DataFrame(
        {
            "open": base,
            "high": base + 1,
            "low": base - 1,
            "close": base,
            "adj_close": base,
            "volume": np.full(n, 1_000_000),
        },
        index=idx,
    )


def test_preprocessor_preserves_chronological_order():
    df = _make_df()
    df = df.sample(frac=1, random_state=42)  # scramble
    cleaned, _ = Preprocessor().prepare(df)
    assert cleaned.index.is_monotonic_increasing


def test_preprocessor_drops_duplicate_timestamps():
    df = _make_df(50)
    df = pd.concat([df, df.iloc[[10]]])  # duplicate one row
    cleaned, report = Preprocessor().prepare(df)
    assert report.duplicates_removed == 1
    assert len(cleaned) == 50


def test_preprocessor_rejects_negative_prices():
    df = _make_df(50)
    df.loc[df.index[5], "close"] = -10.0
    cleaned, report = Preprocessor().prepare(df)
    assert report.non_positive_removed >= 1
    assert (cleaned["close"] > 0).all()


def test_preprocessor_requires_minimum_rows():
    df = _make_df(10)
    with pytest.raises(InsufficientDataError):
        Preprocessor().prepare(df)


def test_no_future_leakage():
    """Cleaning a prefix of the data must equal the cleaned full series up to that prefix."""
    df = _make_df(200)
    full_cleaned, _ = Preprocessor().prepare(df)
    prefix = df.iloc[:150]
    prefix_cleaned, _ = Preprocessor().prepare(prefix)
    # All prefix timestamps must match
    assert list(prefix_cleaned.index) == list(full_cleaned.index[:150])
    # Close prices must match
    assert (prefix_cleaned["close"].values == full_cleaned["close"].values[:150]).all()