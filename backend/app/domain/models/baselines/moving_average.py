"""Moving average baseline: predict zero return."""
import numpy as np
import pandas as pd
from app.domain.models.base import BaseModel


class MovingAverageBaseline(BaseModel):
    name = "moving_average"

    def fit(self, X_train, y_train, X_val=None, y_val=None):
        pass

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        return np.zeros(len(X))
