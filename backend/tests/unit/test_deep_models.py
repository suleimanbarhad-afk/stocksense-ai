"""Verify LSTM and GRU train, predict, and produce uncertainty."""
import numpy as np
import pandas as pd
import pytest


def _make_features(n: int = 200, f: int = 5) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    idx = pd.date_range("2023-01-01", periods=n, freq="D", tz="UTC")
    return pd.DataFrame(
        rng.normal(0, 1, size=(n, f)),
        columns=[f"f{i}" for i in range(f)],
        index=idx,
    )


def test_lstm_trains_and_predicts():
    from app.domain.models.deep.lstm import LSTMModel

    X = _make_features(200)
    y = pd.Series(np.random.default_rng(1).normal(0, 0.01, 200), index=X.index)

    model = LSTMModel(lookback=10, hidden_units=8, epochs=2, batch_size=16)
    model.fit(X.iloc[:150], y.iloc[:150], X.iloc[150:180], y.iloc[150:180])

    preds = model.predict(X.iloc[150:])
    # Predictions have NaN warmup for first lookback-1 rows
    finite = preds[~np.isnan(preds)]
    assert len(finite) > 0
    assert np.all(np.isfinite(finite))


def test_gru_with_uncertainty():
    from app.domain.models.deep.gru import GRUModel

    X = _make_features(200)
    y = pd.Series(np.random.default_rng(1).normal(0, 0.01, 200), index=X.index)

    model = GRUModel(lookback=10, hidden_units=8, epochs=2, batch_size=16)
    model.fit(X.iloc[:150], y.iloc[:150], X.iloc[150:180], y.iloc[150:180])

    mean, std = model.predict_with_uncertainty(X.iloc[150:], n_samples=10)
    finite_mean = mean[~np.isnan(mean)]
    finite_std = std[~np.isnan(std)]
    assert len(finite_mean) > 0
    assert len(finite_std) == len(finite_mean)
    # MC-Dropout should produce non-zero std
    assert np.any(finite_std > 0)