"""Common interface every model must implement."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


@dataclass
class ModelMetrics:
    """Standardized metrics returned by every model."""
    mae: float
    mse: float
    rmse: float
    r2: float
    directional_accuracy: float
    num_test_rows: int


class BaseModel(ABC):
    """Every model (baseline, ML, or deep) implements this interface."""

    name: str = "base"

    @abstractmethod
    def fit(self, X_train: pd.DataFrame, y_train: pd.Series,
            X_val: pd.DataFrame | None = None, y_val: pd.Series | None = None) -> None:
        """Train the model. Baselines may ignore the fit call."""

    @abstractmethod
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """Return predicted values (prices or returns, depending on target)."""

    def save(self, path: Path) -> None:
        """Persist the model. Baselines don't need to save."""
        raise NotImplementedError(f"{self.name} does not support save()")

    @classmethod
    def load(cls, path: Path) -> "BaseModel":
        raise NotImplementedError(f"{cls.__name__} does not support load()")