"""Model experiment + persisted model artifact ORM."""
import uuid
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class ModelExperiment(Base):
    __tablename__ = "model_experiments"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    symbol: Mapped[str] = mapped_column(String(16), index=True, nullable=False)
    model_type: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    horizon: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    feature_set_version: Mapped[str] = mapped_column(String(16), default="v1.0.0")
    status: Mapped[str] = mapped_column(String(16), default="completed", index=True)

    hyperparameters: Mapped[dict] = mapped_column(JSONB, default=dict)
    metrics: Mapped[dict] = mapped_column(JSONB, default=dict)
    baseline_metrics: Mapped[dict] = mapped_column(JSONB, default=dict)
    comparison: Mapped[dict] = mapped_column(JSONB, default=dict)

    artifact_path: Mapped[str | None] = mapped_column(String(512), nullable=True)
    random_seed: Mapped[int] = mapped_column(Integer, default=42)

    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    error_message: Mapped[str | None] = mapped_column(String(1024), nullable=True)


class Prediction(Base):
    __tablename__ = "predictions"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    experiment_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("model_experiments.id", ondelete="CASCADE"), index=True
    )
    symbol: Mapped[str] = mapped_column(String(16), index=True, nullable=False)
    horizon_days: Mapped[int] = mapped_column(Integer, default=1)

    predicted_return_pct: Mapped[Decimal] = mapped_column(nullable=False)
    predicted_direction: Mapped[str] = mapped_column(String(8), nullable=False)
    direction_probability: Mapped[Decimal | None] = mapped_column(nullable=True)
    interval_low: Mapped[Decimal | None] = mapped_column(nullable=True)
    interval_high: Mapped[Decimal | None] = mapped_column(nullable=True)
    last_known_price: Mapped[Decimal] = mapped_column(nullable=False)

    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )


class BacktestRun(Base):
    __tablename__ = "backtest_results"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    experiment_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("model_experiments.id", ondelete="SET NULL"), nullable=True
    )
    symbol: Mapped[str] = mapped_column(String(16), index=True, nullable=False)
    model_type: Mapped[str] = mapped_column(String(32), nullable=False)
    strategy_name: Mapped[str] = mapped_column(String(64), nullable=False)

    start_date: Mapped[str] = mapped_column(String(32))
    end_date: Mapped[str] = mapped_column(String(32))
    trading_days: Mapped[int] = mapped_column(Integer)

    initial_capital: Mapped[Decimal] = mapped_column(nullable=False)
    final_equity: Mapped[Decimal] = mapped_column(nullable=False)
    total_return_pct: Mapped[Decimal] = mapped_column(nullable=False)
    annualized_return_pct: Mapped[Decimal] = mapped_column(nullable=False)
    annualized_volatility_pct: Mapped[Decimal] = mapped_column(nullable=False)
    sharpe_ratio: Mapped[Decimal] = mapped_column(nullable=False)
    max_drawdown_pct: Mapped[Decimal] = mapped_column(nullable=False)
    win_rate_pct: Mapped[Decimal] = mapped_column(nullable=False)
    num_trades: Mapped[int] = mapped_column(Integer)
    total_costs_paid: Mapped[Decimal] = mapped_column(nullable=False)
    benchmark_return_pct: Mapped[Decimal] = mapped_column(nullable=False)
    excess_return_pct: Mapped[Decimal] = mapped_column(nullable=False)

    config: Mapped[dict] = mapped_column(JSONB, default=dict)
    equity_curve: Mapped[list] = mapped_column(JSONB, default=list)

    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )