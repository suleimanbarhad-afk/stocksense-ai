"""XGBoost Regressor wrapper."""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from xgboost import XGBRegressor

from app.domain.models.base import BaseModel


class XGBoostModel(BaseModel):
    name = "xgboost"

    def __init__(self, n_estimators: int = 300, max_depth: int = 6,
                 learning_rate: float = 0.05, subsample: float = 0.8,
                 random_state: int = 42):
        self.model = XGBRegressor(
            n_estimators=n_estimators, max_depth=max_depth,
            learning_rate=learning_rate, subsample=subsample,
            random_state=random_state, n_jobs=-1, verbosity=0,
        )
        self.feature_columns: list[str] = []

    def fit(self, X_train, y_train, X_val=None, y_val=None):
        self.feature_columns = list(X_train.columns)
        eval_set = [(X_val.values, y_val.values)] if X_val is not None else None
        self.model.fit(X_train.values, y_train.values,
                       eval_set=eval_set, verbose=False)

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        return self.model.predict(X[self.feature_columns].values)

    def save(self, path: Path) -> None:
        joblib.dump({"model": self.model, "features": self.feature_columns}, path)

    @classmethod
    def load(cls, path: Path) -> "XGBoostModel":
        data = joblib.load(path)
        obj = cls()
        obj.model = data["model"]
        obj.feature_columns = data["features"]
        return obj