"""Verify backtest engine math on synthetic prices."""
import numpy as np
import pandas as pd
import pytest

from app.domain.backtesting.engine import BacktestEngine
from app.domain.backtesting.strategy import generate_positions


def _make_prices(n: int, trend: float = 0.001) -> pd.Series:
    idx = pd.date_range("2023-01-01", periods=n, freq="D", tz="UTC")
    prices = 100 * np.cumprod(1 + np.full(n, trend))
    return pd.Series(prices, index=idx)


def test_buy_and_hold_matches_benchmark():
    """If we always stay long, strategy return ≈ benchmark (minus costs)."""
    prices = _make_prices(100, trend=0.001)
    positions = np.ones(len(prices), dtype=int)
    engine = BacktestEngine(transaction_cost_bps=0, slippage_bps=0)
    result = engine.run(prices, positions)
    # With zero costs and always long, strategy ≈ benchmark
    assert abs(result.total_return_pct - result.benchmark_return_pct) < 0.1


def test_always_flat_returns_zero():
    """If we never enter, equity stays at initial capital."""
    prices = _make_prices(100)
    positions = np.zeros(len(prices), dtype=int)
    engine = BacktestEngine(transaction_cost_bps=0, slippage_bps=0)
    result = engine.run(prices, positions)
    assert abs(result.total_return_pct) < 0.01
    assert result.num_trades == 0


def test_costs_reduce_returns():
    prices = _make_prices(100, trend=0.001)
    positions = np.ones(len(prices), dtype=int)
    engine_free = BacktestEngine(transaction_cost_bps=0, slippage_bps=0)
    engine_costly = BacktestEngine(transaction_cost_bps=100, slippage_bps=50)
    result_free = engine_free.run(prices, positions)
    result_costly = engine_costly.run(prices, positions)
    # Costly version should have lower return
    assert result_costly.total_return_pct < result_free.total_return_pct


def test_positions_generation():
    preds = np.array([0.01, -0.01, 0.0, 0.005, -0.002])
    positions = generate_positions(preds, threshold=0.0)
    assert list(positions) == [1, 0, 0, 1, 0]