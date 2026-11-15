"""Run walk-forward validation for any model on any symbol."""
import logging

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.db.models import HistoricalPrice, Stock
from app.domain.data.preprocessor import Preprocessor
from app.domain.evaluation.walk_forward import WalkForwardValidator
from app.domain.features.builder import FeatureBuilder
from app.domain.features.targets import make_return_target
from app.services.trainer import MODEL_REGISTRY

logger = logging.getLogger("app")


class WalkForwardService:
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

    def run(
        self,
        symbol: str,
        model_type: str,
        horizon: int = 1,
        n_folds: int = 5,
    ) -> dict:
        if model_type not in MODEL_REGISTRY:
            raise ValueError(f"Unknown model_type '{model_type}'.")

        df = self._load_history(symbol)
        cleaned, _ = Preprocessor().prepare(df)
        fm = FeatureBuilder().build(cleaned)
        y_ret = make_return_target(cleaned["close"], horizon=horizon)
        common_idx = fm.features.index.intersection(y_ret.index)
        X = fm.features.loc[common_idx]
        y = y_ret.loc[common_idx]

        model_class = MODEL_REGISTRY[model_type]
        validator = WalkForwardValidator(n_folds=n_folds)
        report = validator.validate(
            X=X, y=y,
            model_factory=model_class,
            model_type=model_type,
            symbol=symbol.upper(),
            horizon=horizon,
        )

        return {
            "symbol": report.symbol,
            "model_type": report.model_type,
            "horizon": report.horizon,
            "n_folds": report.n_folds,
            "folds": [
                {
                    "fold": f.fold,
                    "train_rows": f.train_rows,
                    "test_rows": f.test_rows,
                    "train_start": f.train_start,
                    "train_end": f.train_end,
                    "test_start": f.test_start,
                    "test_end": f.test_end,
                    "rmse": f.rmse,
                    "mae": f.mae,
                    "r2": f.r2,
                    "directional_accuracy": f.directional_accuracy,
                }
                for f in report.folds
            ],
            "aggregate": {
                "rmse_mean": report.rmse_mean,
                "rmse_std": report.rmse_std,
                "mae_mean": report.mae_mean,
                "mae_std": report.mae_std,
                "r2_mean": report.r2_mean,
                "r2_std": report.r2_std,
                "directional_accuracy_mean": report.directional_accuracy_mean,
                "directional_accuracy_std": report.directional_accuracy_std,
            },
        }