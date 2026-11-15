// ---------- Shared ----------
export interface Stock {
  id: string;
  symbol: string;
  name: string | null;
  exchange: string | null;
  sector: string | null;
  currency: string;
  is_active: boolean;
  created_at: string;
}

export interface PriceBar {
  timestamp: string;
  open: number;
  high: number;
  low: number;
  close: number;
  adj_close: number | null;
  volume: number;
}

// ---------- Experiments ----------
export interface ExperimentMetrics {
  mae: number;
  mse: number;
  rmse: number;
  r2: number;
  directional_accuracy: number;
  num_test_rows: number;
}

export interface ExperimentComparison {
  rmse_improvement_pct: number;
  mae_improvement_pct: number;
  direction_improvement_pts: number;
  beats_baseline: boolean;
}

export interface Experiment {
  id: string;
  symbol: string;
  model_type: string;
  horizon: number;
  status: string;
  metrics: ExperimentMetrics;
  completed_at: string | null;
}

export interface ExperimentDetail extends Experiment {
  feature_set_version: string;
  hyperparameters: Record<string, any>;
  baseline_metrics: ExperimentMetrics;
  comparison: ExperimentComparison;
  artifact_path: string | null;
  random_seed: number;
  started_at: string | null;
}

// ---------- Backtests ----------
export interface BacktestSummary {
  id: string;
  symbol: string;
  model_type: string;
  strategy_name: string;
  total_return_pct: number;
  sharpe_ratio: number;
  max_drawdown_pct: number;
  num_trades: number;
  excess_return_pct: number;
  generated_at: string | null;
}

export interface BacktestDetail extends BacktestSummary {
  start_date: string;
  end_date: string;
  trading_days: number;
  initial_capital: number;
  final_equity: number;
  annualized_return_pct: number;
  annualized_volatility_pct: number;
  win_rate_pct: number;
  total_costs_paid: number;
  benchmark_return_pct: number;
  config: Record<string, any>;
  equity_curve: { date: string; equity: number }[];
}

// ---------- Features ----------
export interface FeatureRow {
  timestamp: string;
  [key: string]: number | string;
}

export interface FeatureResponse {
  symbol: string;
  version: string;
  num_features: number;
  num_rows_returned: number;
  feature_names: string[];
  rows: FeatureRow[];
}

// ---------- API helper types ----------
export type AsyncState<T> = 
  | { status: 'idle' }
  | { status: 'loading' }
  | { status: 'success'; data: T }
  | { status: 'error'; error: string };