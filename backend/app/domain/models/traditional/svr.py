"""Support Vector Regression wrapper."""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR

from app.domain.models.base import BaseModel


class SVRModel(BaseModel):
    name = "svr"

    def __init__(self, C: float = 10.0, epsilon: float = 0.1,
                 kernel: str = "rbf", gamma: str = "scale"):
        self.model = SVR(C=C, epsilon=epsilon, kernel=kernel, gamma=gamma)
        self.scaler = StandardScaler()
        self.feature_columns: list[str] = []

    def fit(self, X_train, y_train, X_val=None, y_val=None):
        self.feature_columns = list(X_train.columns)
        X_scaled = self.scaler.fit_transform(X_train.values)
        self.model.fit(X_scaled, y_train.values)

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        X_scaled = self.scaler.transform(X[self.feature_columns].values)
        return self.model.predict(X_scaled)

    def save(self, path: Path) -> None:
        joblib.dump(
            {"model": self.model, "scaler": self.scaler, "features": self.feature_columns},
            path,
        )

    @classmethod
    def load(cls, path: Path) -> "SVRModel":
        data = joblib.load(path)
        obj = cls()
        obj.model = data["model"]
        obj.scaler = data["scaler"]
        obj.feature_columns = data["features"]
        return obj