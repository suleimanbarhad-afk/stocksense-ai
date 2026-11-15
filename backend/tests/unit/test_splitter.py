"""Verify the chronological splitter never leaks future data into train."""
import numpy as np
import pandas as pd
import pytest

from app.core.exceptions import InsufficientDataError
from app.domain.data.splitter import ChronologicalSplitter


def _make_df(n: int) -> pd.DataFrame:
    idx = pd.date_range("2023-01-01", periods=n, freq="D", tz="UTC")
    return pd.DataFrame({"close": np.arange(n, dtype=float)}, index=idx)


def test_split_preserves_chronology():
    df = _make_df(1000)
    s = ChronologicalSplitter().split(df)
    assert s.train.index.max() < s.validation.index.min()
    assert s.validation.index.max() < s.test.index.min()
    assert len(s.train) + len(s.validation) + len(s.test) == len(df)


def test_split_ratios():
    df = _make_df(1000)
    s = ChronologicalSplitter().split(df)
    assert len(s.train) == 700
    assert len(s.validation) == 150
    assert len(s.test) == 150


def test_split_requires_minimum_rows():
    with pytest.raises(InsufficientDataError):
        ChronologicalSplitter().split(_make_df(50))


def test_invalid_ratios_raise():
    with pytest.raises(ValueError):
        ChronologicalSplitter(train_ratio=0.8, val_ratio=0.3, test_ratio=0.1)