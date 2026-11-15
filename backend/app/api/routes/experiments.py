"""Read-only endpoints for past experiments and backtests."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.db.models import BacktestRun, ModelExperiment
from app.db.session import get_db

router = APIRouter(tags=["history"])


@router.get("/models")
def list_experiments(
    limit: int = Query(50, ge=1, le=500),
    symbol: str | None = Query(None),
    model_type: str | None = Query(None),
    db: Session = Depends(get_db),
):
    q = select(ModelExperiment).order_by(ModelExperiment.completed_at.desc()).limit(limit)
    if symbol:
        q = q.where(ModelExperiment.symbol == symbol.upper())
    if model_type:
        q = q.where(ModelExperiment.model_type == model_type)
    rows = db.scalars(q).all()
    return [
        {
            "id": r.id,
            "symbol": r.symbol,
            "model_type": r.model_type,
            "horizon": r.horizon,
            "status": r.status,
            "metrics": r.metrics,
            "completed_at": r.completed_at.isoformat() if r.completed_at else None,
        }
        for r in rows
    ]


@router.get("/models/{experiment_id}")
def get_experiment(experiment_id: str, db: Session = Depends(get_db)):
    exp = db.get(ModelExperiment, experiment_id)
    if exp is None:
        raise NotFoundError(f"Experiment '{experiment_id}' not found.")
    return {
        "id": exp.id,
        "symbol": exp.symbol,
        "model_type": exp.model_type,
        "horizon": exp.horizon,
        "status": exp.status,
        "feature_set_version": exp.feature_set_version,
        "hyperparameters": exp.hyperparameters,
        "metrics": exp.metrics,
        "baseline_metrics": exp.baseline_metrics,
        "comparison": exp.comparison,
        "artifact_path": exp.artifact_path,
        "random_seed": exp.random_seed,
        "started_at": exp.started_at.isoformat() if exp.started_at else None,
        "completed_at": exp.completed_at.isoformat() if exp.completed_at else None,
    }


@router.get("/backtests")
def list_backtests(
    limit: int = Query(50, ge=1, le=500),
    symbol: str | None = Query(None),
    db: Session = Depends(get_db),
):
    q = select(BacktestRun).order_by(BacktestRun.generated_at.desc()).limit(limit)
    if symbol:
        q = q.where(BacktestRun.symbol == symbol.upper())
    rows = db.scalars(q).all()
    return [
        {
            "id": r.id,
            "symbol": r.symbol,
            "model_type": r.model_type,
            "strategy_name": r.strategy_name,
            "total_return_pct": float(r.total_return_pct),
            "sharpe_ratio": float(r.sharpe_ratio),
            "max_drawdown_pct": float(r.max_drawdown_pct),
            "num_trades": r.num_trades,
            "excess_return_pct": float(r.excess_return_pct),
            "generated_at": r.generated_at.isoformat() if r.generated_at else None,
        }
        for r in rows
    ]


@router.get("/backtests/{backtest_id}")
def get_backtest(backtest_id: str, db: Session = Depends(get_db)):
    bt = db.get(BacktestRun, backtest_id)
    if bt is None:
        raise NotFoundError(f"Backtest '{backtest_id}' not found.")
    return {
        "id": bt.id,
        "symbol": bt.symbol,
        "model_type": bt.model_type,
        "strategy_name": bt.strategy_name,
        "start_date": bt.start_date,
        "end_date": bt.end_date,
        "trading_days": bt.trading_days,
        "initial_capital": float(bt.initial_capital),
        "final_equity": float(bt.final_equity),
        "total_return_pct": float(bt.total_return_pct),
        "annualized_return_pct": float(bt.annualized_return_pct),
        "annualized_volatility_pct": float(bt.annualized_volatility_pct),
        "sharpe_ratio": float(bt.sharpe_ratio),
        "max_drawdown_pct": float(bt.max_drawdown_pct),
        "win_rate_pct": float(bt.win_rate_pct),
        "num_trades": bt.num_trades,
        "total_costs_paid": float(bt.total_costs_paid),
        "benchmark_return_pct": float(bt.benchmark_return_pct),
        "excess_return_pct": float(bt.excess_return_pct),
        "config": bt.config,
        "equity_curve": bt.equity_curve,
        "generated_at": bt.generated_at.isoformat() if bt.generated_at else None,
    }