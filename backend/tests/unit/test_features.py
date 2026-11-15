"""Verify that feature computation never uses future data."""
import numpy as np
import pandas as pd
import pytest

from app.core.exceptions import InsufficientDataError
from app.domain.features.builder import FeatureBuilder
from app.domain.features import targets


def _make_df(n: int = 500) -> pd.DataFrame:
    """Synthetic OHLCV with a deterministic pattern."""
    rng = np.random.default_rng(42)
    idx = pd.date_range("2020-01-01", periods=n, freq="D", tz="UTC")
    close = 100 + np.cumsum(rng.normal(0, 1, n))
    close = np.maximum(close, 1.0)  # keep positive
    return pd.DataFrame(
        {
            "open": close,
            "high": close + 0.5,
            "low": close - 0.5,
            "close": close,
            "adj_close": close,
            "volume": np.full(n, 1_000_000),
        },
        index=idx,
    )


def test_no_lookahead_features():
    """Features computed on a truncated series must match the full series."""
    df = _make_df(500)
    fm_full = FeatureBuilder().build(df)
    df_trunc = df.iloc[:400]
    fm_trunc = FeatureBuilder().build(df_trunc)

    # Only compare indices that exist in both
    common = fm_full.features.index.intersection(fm_trunc.features.index)
    assert len(common) > 100, "Not enough overlap to test"

    pd.testing.assert_frame_equal(
        fm_full.features.loc[common],
        fm_trunc.features.loc[common],
        check_exact=False,
        rtol=1e-9,
        atol=1e-9,
    )


def test_feature_matrix_has_no_nans():
    df = _make_df(500)
    fm = FeatureBuilder().build(df)
    assert not fm.features.isna().any().any()


def test_insufficient_data_raises():
    df = _make_df(50)
    with pytest.raises(InsufficientDataError):
        FeatureBuilder().build(df)


def test_targets_do_not_leak():
    """Target at index i must equal the actual future price at i+horizon."""
    df = _make_df(500)
    close = df["close"]
    for h in (1, 5, 10):
        target = targets.make_regression_target(close, horizon=h)
        for ts in target.index[:5]:
            loc = close.index.get_loc(ts)
            assert close.iloc[loc + h] == target.loc[ts]
        # The last h rows must be absent (no fabricated future values)
        assert len(target) == len(close) - h


def test_direction_target_is_binary():
    df = _make_df(500)
    dirs = targets.make_direction_target(df["close"], horizon=5)
    assert set(dirs.unique()) <= {0, 1}
    assert len(dirs) == len(df) - 5