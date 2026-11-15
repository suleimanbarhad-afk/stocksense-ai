"""Linear Regression wrapper."""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

from app.domain.models.base import BaseModel


class LinearRegressionModel(BaseModel):
    name = "linear_regression"

    def __init__(self, **kwargs):
        self.model = LinearRegression(**kwargs)
        self.feature_columns: list[str] = []

    def fit(self, X_train, y_train, X_val=None, y_val=None):
        self.feature_columns = list(X_train.columns)
        self.model.fit(X_train.values, y_train.values)

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        return self.model.predict(X[self.feature_columns].values)

    def save(self, path: Path) -> None:
        joblib.dump({"model": self.model, "features": self.feature_columns}, path)

    @classmethod
    def load(cls, path: Path) -> "LinearRegressionModel":
        data = joblib.load(path)
        obj = cls()
        obj.model = data["model"]
        obj.feature_columns = data["features"]
        return obj