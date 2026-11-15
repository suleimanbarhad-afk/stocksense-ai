"""Naive persistence baseline: predict tomorrow's return = today's return."""
import numpy as np
import pandas as pd
from app.domain.models.base import BaseModel


class NaivePersistenceModel(BaseModel):
    name = "naive_persistence"

    def fit(self, X_train, y_train, X_val=None, y_val=None):
        pass

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        if "lag_return_1" in X.columns:
            return X["lag_return_1"].values
        return np.zeros(len(X))
