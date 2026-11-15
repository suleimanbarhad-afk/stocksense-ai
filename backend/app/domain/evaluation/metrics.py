"""Regression + direction + baseline-comparison metrics."""
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def regression_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    mae = float(mean_absolute_error(y_true, y_pred))
    mse = float(mean_squared_error(y_true, y_pred))
    rmse = float(np.sqrt(mse))
    # R² only meaningful if variance > 0
    r2 = float(r2_score(y_true, y_pred)) if len(y_true) > 1 else 0.0
    return {"mae": mae, "mse": mse, "rmse": rmse, "r2": r2}


def directional_accuracy(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """% of times the sign of (y_pred - y_last) matches (y_true - y_last)."""
    # Requires a reference "last price"; caller must pass arrays of changes
    true_diff = np.diff(y_true)
    pred_diff = np.diff(y_pred)
    if len(true_diff) == 0:
        return 0.0
    matches = np.sign(true_diff) == np.sign(pred_diff)
    return float(np.mean(matches))


def compare_to_baseline(
    model_metrics: dict, baseline_metrics: dict
) -> dict:
    """Return improvement deltas (positive = model better)."""
    return {
        "rmse_improvement_pct": (
            (baseline_metrics["rmse"] - model_metrics["rmse"])
            / baseline_metrics["rmse"] * 100
            if baseline_metrics["rmse"] > 0 else 0.0
        ),
        "mae_improvement_pct": (
            (baseline_metrics["mae"] - model_metrics["mae"])
            / baseline_metrics["mae"] * 100
            if baseline_metrics["mae"] > 0 else 0.0
        ),
        "direction_improvement_pts": (
            model_metrics["directional_accuracy"] - baseline_metrics["directional_accuracy"]
        ) * 100,
        "beats_baseline": (
            model_metrics["directional_accuracy"] > baseline_metrics["directional_accuracy"]
            and model_metrics["rmse"] <= baseline_metrics["rmse"] * 1.01
        ),
    }