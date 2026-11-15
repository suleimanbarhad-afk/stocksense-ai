"""Verify models train, predict, and compare to baselines."""
import numpy as np
import pandas as pd
from app.domain.features.targets import make_return_target
from app.domain.models.baselines.naive import NaivePersistenceModel
from app.domain.models.traditional.linear_regression import LinearRegressionModel


def _make_features(n=500):
    rng = np.random.default_rng(42)
    idx = pd.date_range("2023-01-01", periods=n, freq="D", tz="UTC")
    close = 100 + np.cumsum(rng.normal(0, 1, n))
    close = np.maximum(close, 1.0)
    close_series = pd.Series(close, index=idx)
    X = pd.DataFrame({
        "lag_close_1": close,
        "lag_return_1": close_series.pct_change().fillna(0.0).values,
        "rolling_mean_20": close_series.rolling(20).mean().bfill().values,
    }, index=idx)
    return X, close_series


def test_linear_regression_trains_and_predicts():
    X, close = _make_features(500)
    y = make_return_target(close, horizon=1)
    common = X.index.intersection(y.index)
    X, y = X.loc[common], y.loc[common]
    train_n = int(len(X) * 0.7)
    model = LinearRegressionModel()
    model.fit(X.iloc[:train_n], y.iloc[:train_n])
    preds = model.predict(X.iloc[train_n:])
    assert len(preds) == len(X) - train_n
    assert np.all(np.isfinite(preds))


def test_naive_model_predicts_last_return():
    """The naive baseline for returns predicts 'today's return = tomorrow's return'."""
    X, _ = _make_features(100)
    model = NaivePersistenceModel()
    model.fit(X, pd.Series(np.zeros(len(X)), index=X.index))
    preds = model.predict(X)
    assert np.allclose(preds, X["lag_return_1"].values)