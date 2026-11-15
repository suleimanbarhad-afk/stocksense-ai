"""Verify walk-forward folds are chronological and non-overlapping."""
import numpy as np
import pandas as pd
import pytest

from app.core.exceptions import InsufficientDataError
from app.domain.evaluation.walk_forward import WalkForwardValidator


def _make_series(n: int) -> pd.DataFrame:
    idx = pd.date_range("2023-01-01", periods=n, freq="D", tz="UTC")
    rng = np.random.default_rng(42)
    X = pd.DataFrame({"f1": rng.normal(0, 1, n), "f2": rng.normal(0, 1, n)}, index=idx)
    y = pd.Series(rng.normal(0, 0.01, n), index=idx)
    return X, y


class _DummyModel:
    """Trivial model that always predicts 0."""
    def fit(self, X, y):
        pass
    def predict(self, X):
        return np.zeros(len(X))


def test_folds_are_chronological():
    X, y = _make_series(500)
    validator = WalkForwardValidator(n_folds=5, initial_train_ratio=0.5)
    report = validator.validate(
        X, y, model_factory=_DummyModel,
        model_type="dummy", symbol="TEST", horizon=1,
    )
    # Verify each fold's test starts after its train ends
    for f in report.folds:
        assert f.train_end < f.test_start
    # Verify folds are sequential
    for i in range(len(report.folds) - 1):
        assert report.folds[i].test_end <= report.folds[i + 1].test_start


def test_walk_forward_requires_minimum_rows():
    X, y = _make_series(100)
    validator = WalkForwardValidator(n_folds=5, initial_train_ratio=0.5)
    with pytest.raises(InsufficientDataError):
        validator.validate(X, y, _DummyModel, "dummy", "TEST", 1)


def test_walk_forward_validates_fold_count():
    with pytest.raises(ValueError):
        WalkForwardValidator(n_folds=1)