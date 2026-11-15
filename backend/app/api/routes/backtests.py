"""Backtesting endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.backtest import BacktestRequest, BacktestResponse
from app.services.backtest_service import BacktestService

router = APIRouter(prefix="/backtests", tags=["backtests"])


@router.post("", response_model=BacktestResponse)
def run_backtest(payload: BacktestRequest, db: Session = Depends(get_db)):
    return BacktestService(db).run(
        symbol=payload.symbol,
        model_type=payload.model_type,
        horizon=payload.horizon,
        train_ratio=payload.train_ratio,
        transaction_cost_bps=payload.transaction_cost_bps,
        slippage_bps=payload.slippage_bps,
        initial_capital=payload.initial_capital,
        threshold=payload.threshold,
    )