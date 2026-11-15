from pydantic import BaseModel, Field


class BacktestRequest(BaseModel):
    symbol: str = Field(..., min_length=1, max_length=16)
    model_type: str
    horizon: int = Field(1, ge=1, le=30)
    train_ratio: float = Field(0.70, ge=0.5, le=0.9)
    transaction_cost_bps: float = Field(10.0, ge=0.0, le=100.0)
    slippage_bps: float = Field(5.0, ge=0.0, le=100.0)
    initial_capital: float = Field(10_000.0, gt=0.0)
    threshold: float = Field(0.005, ge=-1.0, le=1.0)  


class BacktestStrategyOut(BaseModel):
    name: str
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


class BacktestBenchmarkOut(BaseModel):
    name: str
    return_pct: float


class BacktestConfigOut(BaseModel):
    train_ratio: float
    transaction_cost_bps: float
    slippage_bps: float
    initial_capital: float
    threshold: float 


class BacktestEquityPoint(BaseModel):
    date: str
    equity: float


class BacktestResponse(BaseModel):
    symbol: str
    model_type: str
    horizon: int
    config: BacktestConfigOut
    strategy: BacktestStrategyOut
    benchmark: BacktestBenchmarkOut
    excess_return_pct: float
    equity_curve: list[BacktestEquityPoint]
    generated_at: str