# StockSense AI

A production-oriented stock market prediction and analytics platform built with Machine Learning, Deep Learning, and modern software engineering.

## Overview

StockSense AI is a full-stack ML platform for stock market analysis:

- **8 trained models**: Naive, Moving Average, Linear Regression, Random Forest, XGBoost, SVR, LSTM, GRU
- **Real data**: 5+ years of AAPL, MSFT, NVDA, TSLA from Yahoo Finance
- **Rigorous evaluation**: walk-forward validation across 5 folds, backtesting with transaction costs
- **REST API**: 30+ endpoints via FastAPI
- **Modern dashboard**: 7-page React interface with dark theme and live charts
- **Production-ready**: Docker, PostgreSQL, Alembic migrations, 42 tests, 75% coverage

**The honest scientific finding:** On technical-indicator features alone, no model reliably predicts AAPL daily returns better than a naive baseline. This is consistent with the semi-strong Efficient Market Hypothesis.

## Quick Start

```bash
# Enter project
cd stocksense-ai

# Copy environment template
cp .env.example .env

# Generate a real secret key
python -c "import secrets; print(secrets.token_urlsafe(48))"
# Paste the output into .env as SECRET_KEY=

# Start all services
docker compose up --build -d

# Wait 2 minutes, then verify
curl http://localhost:8000/health
## Application Screenshots

### Dashboard
![Dashboard](https://raw.githubusercontent.com/suleimanbarhad-afk/stocksense-ai/main/screenshots/dashboard.png)

### Stock Explorer
![Stock Explorer](screenshots/stock-explorer.png)

### API Documentation
![API Documentation](screenshots/api-documentation.png)
