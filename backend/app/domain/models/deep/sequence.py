"""Build 3D sequences for LSTM/GRU WITHOUT lookahead."""
import numpy as np
import pandas as pd

from app.core.exceptions import InsufficientDataError


def build_sequences(
    X: pd.DataFrame, y: pd.Series, lookback: int = 20
) -> tuple[np.ndarray, np.ndarray, pd.DatetimeIndex]:
    """
    Convert (T, F) features into (N, lookback, F) sequences.

    CRITICAL: For sample i, the sequence is X[i-lookback:i] and the target
    is y[i-1]. This is because X is already aligned so that row i contains
    features known AT time t_i, and y[i] is the return from t_i to t_{i+horizon}.
    We shift by 1 to ensure the target is strictly "future" relative to the
    sequence's last observation.
    """
    if len(X) != len(y):
        # Align indexes defensively
        common = X.index.intersection(y.index)
        X = X.loc[common]
        y = y.loc[common]

    if len(X) < lookback + 10:
        raise InsufficientDataError(
            f"Need >= {lookback + 10} rows for {lookback}-step sequences."
        )

    X_vals = X.values.astype(np.float32)
    y_vals = y.values.astype(np.float32)

    n = len(X_vals) - lookback + 1
    seqs = np.empty((n, lookback, X_vals.shape[1]), dtype=np.float32)
    targets = np.empty(n, dtype=np.float32)
    timestamps = []

    for i in range(lookback - 1, len(X_vals)):
        seq_idx = i - lookback + 1
        seqs[seq_idx] = X_vals[i - lookback + 1 : i + 1]
        targets[seq_idx] = y_vals[i]
        timestamps.append(X.index[i])

    return seqs, targets, pd.DatetimeIndex(timestamps)