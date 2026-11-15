"""Common interface for deep learning models (LSTM, GRU)."""
from abc import ABC, abstractmethod
from pathlib import Path

import numpy as np
import pandas as pd


class BaseDeepModel(ABC):
    name: str = "base_deep"

    @abstractmethod
    def fit(
        self,
        X_train: pd.DataFrame, y_train: pd.Series,
        X_val: pd.DataFrame | None = None, y_val: pd.Series | None = None,
    ) -> None:
        """Train the deep model. Must respect train/val split."""

    @abstractmethod
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """Point predictions."""

    def predict_with_uncertainty(
        self, X: pd.DataFrame, n_samples: int = 30
    ) -> tuple[np.ndarray, np.ndarray]:
        """MC-Dropout: return (mean, std) using N stochastic forward passes.

        Default implementation falls back to a single prediction with
        zero uncertainty. Subclasses should override.
        """
        preds = self.predict(X)
        return preds, np.zeros_like(preds)

    @abstractmethod
    def save(self, path: Path) -> None:
        """Save model to disk (Keras .keras format)."""

    @classmethod
    @abstractmethod
    def load(cls, path: Path) -> "BaseDeepModel":
        """Load model from disk."""