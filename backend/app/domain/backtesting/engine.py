"""Simulate trading a strategy against real prices. Costs included."""
from dataclasses import dataclass
from datetime import datetime

import numpy as np
import pandas as pd


@dataclass
class BacktestResult:
    strategy_name: str
    start_date: str
    end_date: str
    trading_days: int
    initial_capital: float
    final_equity: float
    total_return_pct: float
    annualized_return_pct: float
    annualized_volatility_pct: float
    sharpe_ratio: float
    max_drawdown_pct: float
    win_rate_pct: float
    num_trades: int
    total_costs_paid: float
    benchmark_return_pct: float
    excess_return_pct: float
    equity_curve: list[dict]


class BacktestEngine:
    """
    Long/flat backtest. Sells when prediction goes negative, buys when positive.
    Costs: `transaction_cost_bps` (per side) + `slippage_bps` (per execution).
    Both in basis points (1 bps = 0.01%).
    """

    def __init__(
        self,
        transaction_cost_bps: float = 10.0,
        slippage_bps: float = 5.0,
        initial_capital: float = 10_000.0,
    ):
        self.transaction_cost_bps = transaction_cost_bps
        self.slippage_bps = slippage_bps
        self.initial_capital = initial_capital

    @property
    def _cost_per_trade(self) -> float:
        return (self.transaction_cost_bps + self.slippage_bps) / 10_000.0

    def run(
        self,
        prices: pd.Series,
        positions: np.ndarray,
        strategy_name: str = "model_strategy",
    ) -> BacktestResult:
        """
        prices: Series of close prices, indexed by date, aligned to positions.
        positions: array of 0/1 (flat/long), same length as prices.
        """
        if len(prices) != len(positions):
            raise ValueError(
                f"Length mismatch: {len(prices)} prices vs {len(positions)} positions."
            )
        if len(prices) < 2:
            raise ValueError("Need at least 2 price bars.")

        prices = prices.reset_index(drop=True)
        positions = np.asarray(positions, dtype=int)

        equity = self.initial_capital
        equity_curve = [equity]
        num_trades = 0
        total_costs_paid = 0.0
        daily_returns = []

        current_pos = 0  # start flat
        for t in range(1, len(prices)):
            # 1) Execute yesterday's decision at today's open
            target_pos = int(positions[t - 1])
            price_today = float(prices.iloc[t])

            if target_pos != current_pos:
                # Pay costs on the traded notional
                notional = equity * abs(target_pos - current_pos)
                cost = notional * self._cost_per_trade
                equity -= cost
                total_costs_paid += cost
                num_trades += 1

            # 2) Hold position through today
            prev_price = float(prices.iloc[t - 1])
            if current_pos == 1 or target_pos == 1:
                # If we changed to long, we now hold; if we were long, we still do
                pos_for_return = max(current_pos, target_pos)
            else:
                pos_for_return = 0

            if pos_for_return == 1:
                day_return = price_today / prev_price - 1
                equity *= (1 + day_return)

            daily_returns.append(equity / equity_curve[-1] - 1 if equity_curve else 0.0)
            equity_curve.append(equity)
            current_pos = target_pos

        # Benchmark: buy and hold
        initial_price = float(prices.iloc[0])
        final_price = float(prices.iloc[-1])
        benchmark_return = (final_price / initial_price - 1) * 100

        # Aggregate stats
        initial = self.initial_capital
        final = equity
        total_return = (final / initial - 1) * 100
        n_days = len(prices)
        years = n_days / 252.0
        if years > 0:
            annualized = ((final / initial) ** (1 / years) - 1) * 100
        else:
            annualized = 0.0

        dr = np.array(daily_returns)
        dr = dr[np.isfinite(dr)]
        ann_vol = float(dr.std() * np.sqrt(252) * 100) if len(dr) > 1 else 0.0
        sharpe = (
            float(dr.mean() / dr.std() * np.sqrt(252)) if len(dr) > 1 and dr.std() > 0 else 0.0
        )

        # Max drawdown
        eq = np.array(equity_curve)
        running_max = np.maximum.accumulate(eq)
        drawdowns = (eq / running_max - 1) * 100
        max_dd = float(drawdowns.min())

        win_rate = float(np.mean(dr > 0) * 100) if len(dr) > 0 else 0.0

        return BacktestResult(
            strategy_name=strategy_name,
            start_date=prices.index[0].isoformat() if hasattr(prices.index[0], 'isoformat') else str(prices.index[0]),
            end_date=prices.index[-1].isoformat() if hasattr(prices.index[-1], 'isoformat') else str(prices.index[-1]),
            trading_days=n_days,
            initial_capital=initial,
            final_equity=final,
            total_return_pct=total_return,
            annualized_return_pct=annualized,
            annualized_volatility_pct=ann_vol,
            sharpe_ratio=sharpe,
            max_drawdown_pct=max_dd,
            win_rate_pct=win_rate,
            num_trades=num_trades,
            total_costs_paid=total_costs_paid,
            benchmark_return_pct=benchmark_return,
            excess_return_pct=total_return - benchmark_return,
            equity_curve=[
                {"date": str(prices.index[i].date()) if hasattr(prices.index[i], 'date') else str(prices.index[i]),
                 "equity": float(equity_curve[i])}
                for i in range(len(equity_curve))
            ],
        )