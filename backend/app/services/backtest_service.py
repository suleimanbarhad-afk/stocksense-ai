"""Orchestrate a full backtest: train → predict → backtest → report."""
import logging
from datetime import datetime, timezone

import numpy as np
import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import InsufficientDataError, NotFoundError
from app.db.models import HistoricalPrice, Stock
from app.domain.backtesting.engine import BacktestEngine
from app.domain.backtesting.strategy import generate_positions
from app.domain.data.preprocessor import Preprocessor
from app.domain.features.builder import FeatureBuilder
from app.domain.features.targets import make_return_target
from app.services.trainer import MODEL_REGISTRY

logger = logging.getLogger("app")


class BacktestService:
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
        train_ratio: float = 0.70,
        transaction_cost_bps: float = 10.0,
        slippage_bps: float = 5.0,
        initial_capital: float = 10_000.0,
        threshold: float = 0.005,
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

        if len(X) < 300:
            raise InsufficientDataError("Need >= 300 rows for backtesting.")

        n = len(X)
        train_end = int(n * train_ratio)
        X_train, y_train = X.iloc[:train_end], y.iloc[:train_end]
        X_test, y_test = X.iloc[train_end:], y.iloc[train_end:]

        model = MODEL_REGISTRY[model_type]()
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

        valid = ~np.isnan(y_pred)
        X_test_valid = X_test[valid]
        y_pred_valid = y_pred[valid]

        if len(y_pred_valid) < 10:
            raise InsufficientDataError("Too few valid predictions for backtest.")

        positions = generate_positions(y_pred_valid, threshold=threshold)
        prices = cleaned["close"].loc[X_test_valid.index]

        engine = BacktestEngine(
            transaction_cost_bps=transaction_cost_bps,
            slippage_bps=slippage_bps,
            initial_capital=initial_capital,
        )
        result = engine.run(prices, positions, strategy_name=f"{model_type}_long_flat")

        return {
            "symbol": symbol.upper(),
            "model_type": model_type,
            "horizon": horizon,
            "config": {
                "train_ratio": train_ratio,
                "transaction_cost_bps": transaction_cost_bps,
                "slippage_bps": slippage_bps,
                "initial_capital": initial_capital,
                "threshold": threshold,
            },
            "strategy": {
                "name": result.strategy_name,
                "start_date": result.start_date,
                "end_date": result.end_date,
                "trading_days": result.trading_days,
                "initial_capital": result.initial_capital,
                "final_equity": result.final_equity,
                "total_return_pct": result.total_return_pct,
                "annualized_return_pct": result.annualized_return_pct,
                "annualized_volatility_pct": result.annualized_volatility_pct,
                "sharpe_ratio": result.sharpe_ratio,
                "max_drawdown_pct": result.max_drawdown_pct,
                "win_rate_pct": result.win_rate_pct,
                "num_trades": result.num_trades,
                "total_costs_paid": result.total_costs_paid,
            },
            "benchmark": {
                "name": "buy_and_hold",
                "return_pct": result.benchmark_return_pct,
            },
            "excess_return_pct": result.excess_return_pct,
            "equity_curve": result.equity_curve,
            "generated_at": datetime.now(timezone.utc).isoformat(),
        }