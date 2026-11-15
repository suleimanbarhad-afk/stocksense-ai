# Methodology

This document describes the machine learning approach used in StockSense AI.

## 1. Problem Statement

**Task:** Predict whether a given stock's next-day return will be positive or negative, and estimate the magnitude of that return.

**Why this is hard:** Daily stock returns are widely believed to be close to a random walk. Any edge from technical indicators alone is likely small and unstable.

**Our approach:** Instead of claiming we can beat the market, we rigorously evaluate 8 models across 5 walk-forward folds, quantify uncertainty, and report honest findings — even when they're negative.

## 2. Data

### Source
- **Provider:** Yahoo Finance via `yfinance`
- **Symbols:** AAPL, MSFT, NVDA, TSLA (plus 8 more seeded stocks)
- **Period:** 5 years (Nov 2021 – Nov 2026)
- **Frequency:** Daily bars
- **Fields:** Open, High, Low, Close, Adjusted Close, Volume

### Data Handling
- **Idempotent ingestion** — re-running never creates duplicates (enforced by `uq_price_key` unique constraint)
- **Auto-adjustment** — prices adjusted for stock splits and dividends
- **Market holidays** — accepted as gaps; never fabricated
- **Validation on ingest** — reject non-positive prices, drop NaN rows, cap returns beyond ±50%

## 3. Feature Engineering

We compute **37 features** across 6 categories, using **only past and current data** at every timestamp.

### Trend Features
- `sma_20`, `sma_50`, `sma_200` — Simple Moving Averages
- `ema_12`, `ema_26` — Exponential Moving Averages
- `macd`, `macd_signal`, `macd_hist` — MACD line, signal, histogram

### Momentum Features
- `rsi_14` — Relative Strength Index (Wilder's smoothing)
- `stoch_k`, `stoch_d` — Stochastic Oscillator
- `roc_10` — 10-day Rate of Change

### Volatility Features
- `bb_upper`, `bb_middle`, `bb_lower`, `bb_width`, `bb_percent_b` — Bollinger Bands
- `atr_14` — Average True Range
- `rolling_std_20` — 20-day return volatility

### Volume Features
- `volume_ma_20` — 20-day volume average
- `obv` — On-Balance Volume
- `volume_change_pct` — Day-over-day volume % change

### Statistical Features
- `daily_return`, `log_return` — Raw return measures
- `rolling_mean_20`, `rolling_var_20` — 20-day rolling stats
- `close_zscore_20` — Z-score of close relative to 20-day mean/std

### Lag Features (for time-series models)
- `lag_close_1, 2, 3, 5, 10` — Past prices
- `lag_return_1, 2, 3, 5, 10` — Past returns

### The No-Lookahead Guarantee

Every feature at time **t** is computed using **only data available at or before t**. This is enforced by:

1. **Rolling windows** — `.rolling(window)` uses only past values by default
2. **Explicit `shift()`** — lags shift data forward
3. **A regression test** (`test_no_lookahead_features`) that:
   - Computes features on the full 500-row dataset
   - Computes features on the first 400 rows
   - **Asserts the overlapping 400 rows are identical** — proving no future data leaked in

If this test ever fails, we have a data leakage bug that invalidates all results.

## 4. Targets

We predict **returns**, not prices. Why?

- **Price levels are highly autocorrelated** — predicting tomorrow ≈ today trivially achieves R² = 0.92, which is meaningless
- **Returns are stationary** — bounded variance, no drift, comparable across time periods
- **The scientific question** is "can we predict direction and magnitude of the *change*?", which is what trading models need

Target formula: