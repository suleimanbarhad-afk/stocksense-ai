"""Orchestrate training, evaluation, and model persistence."""
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import InsufficientDataError, NotFoundError
from app.db.models import HistoricalPrice, Stock
from app.domain.data.preprocessor import Preprocessor
from app.domain.evaluation.metrics import (
    compare_to_baseline, regression_metrics,
)
from app.domain.models.deep.gru import GRUModel
from app.domain.models.deep.lstm import LSTMModel
from app.domain.features.builder import FeatureBuilder
from app.domain.features.targets import make_return_target
from app.domain.models.base import BaseModel
from app.domain.models.baselines.moving_average import MovingAverageBaseline
from app.domain.models.baselines.naive import NaivePersistenceModel
from app.domain.models.traditional.linear_regression import LinearRegressionModel
from app.domain.models.traditional.random_forest import RandomForestModel
from app.domain.models.traditional.svr import SVRModel
from app.domain.models.traditional.xgboost import XGBoostModel


logger = logging.getLogger("app")

ARTIFACTS_DIR = Path("/app/backend/artifacts")
ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

MODEL_REGISTRY: dict[str, type[BaseModel]] = {
    "naive_persistence": NaivePersistenceModel,
    "moving_average": MovingAverageBaseline,
    "linear_regression": LinearRegressionModel,
    "random_forest": RandomForestModel,
    "xgboost": XGBoostModel,
    "svr": SVRModel,
    "gru": GRUModel,
    "lstm": LSTMModel,
}


class TrainerService:
    def __init__(self, db: Session):
        self.db = db

    def _load_history(self, symbol: str) -> pd.DataFrame:
        stock = self.db.scalar(select(Stock).where(Stock.symbol == symbol.upper()))
        if stock is None:
            raise NotFoundError(f"Stock '{symbol}' not found.")
        rows = self.db.scalars(
            select(HistoricalPrice)
            .where(HistoricalPrice.stock_id == stock.id)
            .order_by(HistoricalPrice.timestamp.asc())
        ).all()
        return pd.DataFrame([{
            "timestamp": r.timestamp, "open": float(r.open), "high": float(r.high),
            "low": float(r.low), "close": float(r.close),
            "adj_close": float(r.adj_close) if r.adj_close else float(r.close),
            "volume": int(r.volume),
        } for r in rows]).set_index("timestamp")

    def train(self, symbol: str, model_type: str, horizon: int = 1, seed: int = 42) -> dict:
        if model_type not in MODEL_REGISTRY:
            raise ValueError(f"Unknown model_type '{model_type}'.")
        if horizon < 1:
            raise ValueError("Horizon must be >= 1.")

        # 1. Load + clean
        df = self._load_history(symbol)
        cleaned, _ = Preprocessor().prepare(df)

        # 2. Build features + RETURN target (not price!)
        fm = FeatureBuilder().build(cleaned)
        y_ret = make_return_target(cleaned["close"], horizon=horizon)
        common_idx = fm.features.index.intersection(y_ret.index)
        X = fm.features.loc[common_idx]
        y = y_ret.loc[common_idx]

        if len(X) < 300:
            raise InsufficientDataError(f"Not enough rows (got {len(X)}, need >= 300).")

        # 3. Chronological split
        n = len(X)
        train_end = int(n * 0.70)
        val_end = int(n * 0.85)
        X_train, y_train = X.iloc[:train_end], y.iloc[:train_end]
        X_val, y_val = X.iloc[train_end:val_end], y.iloc[train_end:val_end]
        X_test, y_test = X.iloc[val_end:], y.iloc[val_end:]

        # 4. Fit
        model = MODEL_REGISTRY[model_type]()
        model.fit(X_train, y_train, X_val, y_val)
        y_pred = model.predict(X_test)

        # 5. Metrics on RETURNS
        metrics = regression_metrics(y_test.values, y_pred)

        # 6. Direction accuracy: sign(predicted return) vs sign(actual return)
        true_sign = np.sign(y_test.values)
        pred_sign = np.sign(y_pred)
        mask = true_sign != 0
        dir_acc = float(np.mean(true_sign[mask] == pred_sign[mask])) if mask.any() else 0.5
        metrics["directional_accuracy"] = dir_acc
        metrics["num_test_rows"] = int(len(y_test))

        # 7. Baseline
        naive = NaivePersistenceModel()
        naive.fit(X_train, y_train)
        y_naive = naive.predict(X_test)
        naive_metrics = regression_metrics(y_test.values, y_naive)
        naive_sign = np.sign(y_naive)
        naive_dir = float(np.mean(true_sign[mask] == naive_sign[mask])) if mask.any() else 0.5
        naive_metrics["directional_accuracy"] = naive_dir
        naive_metrics["num_test_rows"] = int(len(y_test))

        comparison = compare_to_baseline(metrics, naive_metrics)

        # 8. Persist artifact
        experiment_id = str(uuid.uuid4())
        artifact_path = None
        if model_type not in ("naive_persistence", "moving_average"):
            artifact_path = ARTIFACTS_DIR / f"{experiment_id}.joblib"
            model.save(artifact_path)

        logger.info("training_complete", extra={
            "experiment_id": experiment_id,
            "symbol": symbol, "model": model_type, "horizon": horizon,
            **metrics,
        })

        return {
            "experiment_id": experiment_id,
            "symbol": symbol.upper(),
            "model_type": model_type,
            "horizon": horizon,
            "metrics": metrics,
            "baseline_metrics": naive_metrics,
            "comparison": comparison,
            "artifact_path": str(artifact_path) if artifact_path else None,
            "trained_at": datetime.now(timezone.utc).isoformat(),
        }