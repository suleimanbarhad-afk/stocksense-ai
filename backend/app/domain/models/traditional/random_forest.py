"""Random Forest Regressor wrapper."""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

from app.domain.models.base import BaseModel


class RandomForestModel(BaseModel):
    name = "random_forest"

    def __init__(self, n_estimators: int = 200, max_depth: int = 10,
                 random_state: int = 42, n_jobs: int = -1):
        self.model = RandomForestRegressor(
            n_estimators=n_estimators, max_depth=max_depth,
            random_state=random_state, n_jobs=n_jobs,
        )
        self.feature_columns: list[str] = []

    def fit(self, X_train, y_train, X_val=None, y_val=None):
        self.feature_columns = list(X_train.columns)
        self.model.fit(X_train.values, y_train.values)

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        return self.model.predict(X[self.feature_columns].values)

    def save(self, path: Path) -> None:
        joblib.dump({"model": self.model, "features": self.feature_columns}, path)

    @classmethod
    def load(cls, path: Path) -> "RandomForestModel":
        data = joblib.load(path)
        obj = cls()
        obj.model = data["model"]
        obj.feature_columns = data["features"]
        return obj