# Limitations

This document lists the honest limitations of StockSense AI. Understanding these is essential for correct interpretation.

## 1. Data Limitations

- **Single asset class** — Only equity stocks tested. No futures, options, or derivatives.
- **Daily frequency only** — Intraday data (minute or second bars) might reveal different patterns.
- **Adjusted prices** — Yahoo Finance's adjusted close is good but not perfect for splits/dividends.
- **Survivorship bias** — We track stocks that still exist today. Delisted stocks are excluded.
- **No fundamental data** — Technical indicators only. No P/E, earnings, or other fundamentals.

## 2. Feature Engineering Limitations

- **Technical indicators only** — 37 features, all derived from price and volume. This is a well-known limitation in academic finance.
- **No sentiment analysis** — News headlines, social media, and earnings calls are not analyzed.
- **No macro features** — Interest rates, VIX, sector rotation are not included.
- **Fixed lookback windows** — SMA-200 requires 200 days of history. New stocks with < 200 days of data cannot have all features.

## 3. Model Limitations

- **Small dataset** — ~1,000 effective samples after warmup. Deep learning typically needs 10,000+.
- **R² ≈ 0 is the ceiling** — For daily returns, the trivial predictor (always predict 0) has R² = 0. Anything above R² = 0.05 would be extraordinary.
- **No online learning** — Models must be retrained from scratch. No incremental updates.
- **No ensembling** — We test models individually. A stacked ensemble might help marginally.

## 4. Evaluation Limitations

- **Single stock, single period** — All results are from AAPL 2021-2026. Results may differ on other stocks or periods.
- **Walk-forward with 5 folds** — More folds (10+) would give better statistical confidence but take longer to train.
- **Directional accuracy near 50%** — The 50.7-52.1% we achieved is within statistical noise. A chi-square test on 5 folds would likely fail to reject the null hypothesis that accuracy = 50%.
- **No multiple hypothesis correction** — We tested 8 models. With Bonferroni correction, none of the "wins" would survive.

## 5. Backtesting Limitations

- **Long/flat only** — No short selling, no leverage, no options strategies.
- **Simple execution model** — Assumes fill at next-day close. Real execution has slippage, queue priority, partial fills.
- **Transaction costs are estimates** — 10 bps commission is typical for retail, but real costs vary.
- **No regime analysis** — Results during bull markets ≠ results during bear markets. We don't segment by regime.
- **Single backtest** — LSTM's +4.35% excess return came from one period. Walk-forward backtesting is needed to validate.

## 6. Engineering Limitations

- **Single-instance deployment** — No horizontal scaling, no load balancer. This is a demo/portfolio project, not enterprise production.
- **No rate limiting on training** — A malicious user could trigger many expensive model trainings.
- **No authentication** — The API is open. Production deployment would need JWT or API keys.
- **No HTTPS** — Local Docker uses HTTP. Production would need TLS termination.
- **Synchronous training** — Long training (LSTM/GRU) blocks the API request. Production would use a job queue.
- **`@ts-ignore` in frontend** — Two lines in `CandlestickChart.tsx` skip TypeScript checks due to a `lightweight-charts` version mismatch. Should be fixed in a future iteration.

## 7. Academic Limitations

- **No formal statistical tests** — We report mean ± std but do not run paired t-tests or Mann-Whitney U tests across folds. A rigorous paper would.
- **No ablation studies** — We test all 37 features together. Removing feature groups (e.g., "what happens with only trend features?") would reveal what's actually contributing signal.
- **No cross-asset validation** — We test on AAPL. Testing on 20+ stocks would confirm generalizability.
- **No literature comparison** — We cite Fama (1970) and Gu-Kelly-Xiu (2020) but do not reproduce their exact experiments.

## 8. What Would Improve Results

If we wanted to genuinely beat the baseline, we would need:

1. **Alternative data** — Satellite imagery, credit card transactions, shipping data
2. **Intraday data** — Sub-daily patterns may have more signal than daily bars
3. **Event-driven features** — Earnings releases, dividend announcements, news events
4. **Macro context** — VIX regime, Fed policy, yield curves
5. **Portfolio-level modeling** — Cross-sectional strategies (long winners, short losers) often work better than single-asset prediction
6. **Ensembling** — Stack multiple models; even weak individual predictions can combine into stronger signals

**None of these were implemented** because they would move the project well beyond its scope. The current scope is: build a complete ML platform, honestly evaluate it, and report what we find. And that we did.

## Final Honest Statement

StockSense AI is a **working ML platform**, not a **profitable trading system**. The negative results are the honest findings of a rigorously-designed experiment. Any use of this system for actual trading would require significant additional work, and the current system would likely lose money after costs.

This is **scientifically expected** — and reporting it honestly is more valuable than claiming false success.