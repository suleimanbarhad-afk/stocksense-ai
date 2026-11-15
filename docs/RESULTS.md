# Results

All results below come from the actual experiments run during development. Nothing is fabricated.

## Dataset

- **Stock:** AAPL
- **Period:** Nov 15, 2021 – Nov 13, 2026
- **Trading days:** 1,255
- **Data source:** Yahoo Finance

## Single-Fold Results (70/15/15 split)

| Model | RMSE | R² | Directional |
|---|---|---|---|
| **GRU** 🥇 | **0.0170** | **-0.014** | **54.3%** |
| Linear Regression | 0.0172 | -0.052 | 45.3% |
| Moving Average | 0.0170 | -0.022 | 0.0%* |
| Naive Baseline | 0.0234 | -0.922 | 49.3% |
| LSTM | 0.0243 | -1.071 | 56.4%** |
| XGBoost | 0.0268 | -1.557 | 45.3% |
| SVR | 0.0309 | -2.394 | **54.7%** |
| Random Forest | 0.0639 | **-13.48** | 45.3% |

*Moving Average predicts flat returns → directional accuracy undefined
**LSTM best on direction but worse on regression

**Key findings:**
- **GRU was the only model to beat the naive baseline** on both RMSE (+27.4%) and directional accuracy (+5.0 pts)
- **Random Forest catastrophically overfit** — R² = -13.48 means predictions are 13× worse than predicting the mean
- **LSTM was the direction specialist** — 56.4% directional accuracy, worse on magnitude
- **Simple models won** — Linear Regression beat XGBoost and Random Forest by a wide margin

## Walk-Forward Validation (5 folds)

| Model | Dir. Mean | Dir. Std | R² Mean | RMSE Mean |
|---|---|---|---|---|
| Naive | 49.9% | ±4.5% | -0.977 | 0.0239 |
| Linear Regression | 48.0% | **±2.7%** | **-0.008** | 0.0173 |
| LSTM | **52.1%** | ±3.3% | -0.879 | 0.0219 |
| GRU | 50.7% | ±4.6% | -0.047 | **0.0173** |

**Key findings:**
- **Phase 7's 54.3% GRU result didn't fully generalize** — walk-forward reduced it to 50.7% ± 4.6%
- **Linear Regression hit R² = -0.008 ± 0.010** — essentially at the theoretical ceiling
- **LSTM's 52.1% ± 3.3%** held up better than GRU across folds
- **No model reliably predicted direction** — all results are within noise of 50%

## Backtest Results (threshold = 0.1%)

| Model | Trades | Total Return | Sharpe | Max DD | vs Benchmark |
|---|---|---|---|---|---|
| **LSTM** | 7 | **+55.78%** | **1.676** | -13.82% | **+4.35%** |
| GRU | 1 | +51.20% | 1.545 | -13.82% | -0.23% |
| Linear Regression | 0 | 0.00% | 0.0 | 0.0% | -54.53% |
| **Buy & Hold** | — | **+51.43%** | — | — | (benchmark) |

**Key findings:**
- **LSTM's long/flat strategy beat buy-and-hold by +4.35%** — the only positive result
- **GRU and LR made too few trades** — GRU predicted near-zero returns so rarely triggered a position
- **Transaction costs consumed the edge** — LSTM paid $144.85 in costs, but its gains came from avoiding drawdowns
- **A single backtest is not proof of a tradeable strategy** — 4.35% over 14 months is marginal and could be regime-dependent

## Final Verdict

**The honest scientific result:** On 5 years of AAPL data with 37 technical features, no model reliably outperforms a naive baseline on walk-forward direction prediction. The GRU's apparent edge in single-split evaluation did not survive walk-forward validation. This is consistent with the semi-strong Efficient Market Hypothesis.

**The practical result:** LSTM's long/flat strategy barely beat buy-and-hold (+4.35%) in one backtest period. This is likely due to luck (avoiding drawdowns during specific market regimes) rather than a genuine edge. Walk-forward backtesting would be needed to validate.

**What we can claim:**
- ✅ The platform is a complete, working ML system
- ✅ 8 models were trained honestly with rigorous evaluation
- ✅ The results match the academic literature (simple models beat complex on tabular financial data)
- ✅ The negative results are scientifically valuable and honest

**What we cannot claim:**
- ❌ The system reliably predicts stock returns
- ❌ The backtests represent guaranteed profits
- ❌ Technical indicators alone provide tradeable edge