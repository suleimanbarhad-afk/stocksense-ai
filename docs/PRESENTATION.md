# StockSense AI — Project Presentation

A 15-slide outline for a 15-20 minute demo/defense.

---

## Slide 1: Title
**StockSense AI — A Full-Stack ML Platform for Stock Market Prediction**
- Your name, date
- GitHub link, live demo link

## Slide 2: Problem
*"Can we predict tomorrow's stock price from today's technical indicators?"*
- **Business framing:** Retail traders want an analytical edge
- **Technical framing:** Time-series prediction with strict no-leakage
- **Scientific framing:** Does this refute or support EMH?

## Slide 3: Solution Overview
- **8 ML models** trained and compared
- **Real AAPL/MSFT/NVDA/TSLA data** from Yahoo Finance
- **Walk-forward validation** for honest evaluation
- **Backtesting with transaction costs**
- **Full-stack dashboard** (FastAPI + React + PostgreSQL)

## Slide 4: Architecture
*(Insert architecture diagram from README)*
- **Domain-driven design** — pure business logic, no framework coupling
- **Layered API** — routes → services → domain → DB
- **Docker-based** — dev and prod compose files

## Slide 5: Data Pipeline
1. Fetch OHLCV via yfinance
2. Validate (reject non-positive, drop NaN)
3. Store in PostgreSQL (idempotent)
4. Feature engineer (37 indicators)
5. Chronological split (70/15/15)
6. Train, evaluate, persist

## Slide 6: Feature Engineering
- **37 features** across trend, momentum, volatility, volume, statistical, lag categories
- **No-lookahead guarantee** — verified by regression test
- **Example:** `test_no_lookahead_features` computes features on 500 rows vs. first 400 rows and asserts identical overlap

## Slide 7: The 8 Models
- Baselines: Naive, Moving Average
- Traditional: Linear Regression, Random Forest, XGBoost, SVR
- Deep Learning: LSTM, GRU
- **Common interface** — every model implements `fit`, `predict`, `save`, `load`

## Slide 8: Evaluation Methodology
- **Single-split (70/15/15)** — first sanity check
- **Walk-forward (5 folds)** — the industry standard
- **Metrics:** MAE, RMSE, R², directional accuracy
- **Baseline comparison** — every result is `beats_baseline: true/false`

## Slide 9: Single-Split Results
*(Paste the single-fold table from RESULTS.md)*

**Headline:** GRU beat baseline. Random Forest catastrophically overfit.

## Slide 10: Walk-Forward Results
*(Paste the walk-forward table from RESULTS.md)*

**Headline:** None of the models reliably beat a coin flip across folds.

## Slide 11: Backtesting
*(Paste the backtest table)*

**Headline:** LSTM barely beat buy-and-hold (+4.35%) — likely luck, not edge.

## Slide 12: The Dashboard
- 7 pages: Overview, Explorer, Predictions, Model Lab, Backtesting, Reports, Settings
- Real AAPL candlestick chart from live database
- Model training via UI
- *(Insert screenshots — the beautiful dark dashboard)*

## Slide 13: Engineering
- **42 tests passing**, 75% coverage
- **30+ REST endpoints** with FastAPI
- **Multi-stage Docker** — 229 MB backend, 75 MB frontend
- **PostgreSQL** with production-tuned connection pool
- **Health checks** on all services

## Slide 14: The Honest Result
*"On technical indicators alone, no model reliably beats a naive baseline."*

- **Consistent with academic literature** (Fama 1970, Gu-Kelly-Xiu 2020)
- **Negative results are valuable** — they save future researchers time
- **The platform itself is the contribution** — it's reusable infrastructure

## Slide 15: Future Work
- **Add alternative data** (news, satellite, credit card)
- **Intraday frequency** (minute bars)
- **Portfolio strategies** (cross-sectional ranking)
- **Ensemble models** (stack predictions)
- **Production auth/rate-limiting**
- **Walk-forward backtesting** (validate LSTM edge)

---

## Demo Script (5 min)

1. **Open dashboard** (`localhost:5173`) — show the overview page with real stats
2. **Click Stock Explorer** — show AAPL candlestick chart from DB
3. **Click Model Lab** — train a Linear Regression model live (5 seconds)
4. **Show past experiments** — the newly trained model appears in the table
5. **Click Backtesting** — run LSTM backtest, show equity curve
6. **Open API docs** (`localhost:8000/docs`) — show the 30+ endpoints
7. **Run `docker compose exec api pytest -q`** — show 42 passing tests