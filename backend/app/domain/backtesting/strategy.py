"""Long/flat trading strategy based on model return predictions."""
from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class Trade:
    entry_date: str
    exit_date: str | None
    entry_price: float
    exit_price: float | None
    return_pct: float | None


def generate_positions(predicted_returns: np.ndarray, threshold: float = 0.0) -> np.ndarray:
    """
    Convert predicted returns to positions.
    +1 = long, 0 = flat, -1 = short (unused in this strategy).
    """
    return np.where(predicted_returns > threshold, 1, 0).astype(int)