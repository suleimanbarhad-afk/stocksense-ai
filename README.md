![StockSense AI Banner](screenshots/stocksense-banner.png)
# StockSense AI

A production-oriented stock market prediction and analytics platform built with Machine Learning, Deep Learning, and modern software engineering.

## Overview

StockSense AI is a full-stack ML platform for stock market analysis:

- **8 trained models**: Naive, Moving Average, Linear Regression, Random Forest, XGBoost, SVR, LSTM, GRU
- **Real data**: 5+ years of AAPL, MSFT, NVDA, TSLA from Yahoo Finance
- **Rigorous evaluation**: Walk-forward validation across 5 folds, backtesting with transaction costs
- **REST API**: 30+ endpoints via FastAPI
- **Modern dashboard**: 7-page React interface with dark theme and live charts
- **Production-ready**: Docker, PostgreSQL, Alembic migrations, 42 tests, 75% coverage

**The honest scientific finding:** On technical-indicator features alone, no model reliably predicts AAPL daily returns better than a naive baseline. This is consistent with the semi-strong Efficient Market Hypothesis.

## Quick Start

### Prerequisites

- Python 3.11+
- Docker and Docker Compose
- Git

### Installation

**1. Clone the repository**

```bash
git clone https://github.com/suleimanbarhad-afk/stocksense-ai.git
cd stocksense-ai
```

**2. Copy the environment template**

```bash
cp .env.example .env
```

**3. Generate a secret key**

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Copy the generated value into `.env`:

```env
SECRET_KEY=your_generated_secret_key
```

**4. Start the application**

```bash
docker compose up --build -d
```

**5. Verify the API**

```bash
curl http://localhost:8000/health
```

The API documentation should be available at:

http://localhost:8000/docs

## Application Screenshots

### Dashboard

![StockSense AI Dashboard](https://raw.githubusercontent.com/suleimanbarhad-afk/stocksense-ai/main/screenshots/dashboard.png)

### Stock Explorer

![StockSense AI Stock Explorer](https://raw.githubusercontent.com/suleimanbarhad-afk/stocksense-ai/main/screenshots/stock-explorer.png)

### API Documentation

![StockSense AI API Documentation](https://raw.githubusercontent.com/suleimanbarhad-afk/stocksense-ai/main/screenshots/api-documentation.png)

## Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React |
| Machine Learning | Scikit-learn, XGBoost |
| Deep Learning | LSTM, GRU |
| Database | PostgreSQL |
| Migrations | Alembic |
| Data Source | Yahoo Finance |
| Containerization | Docker, Docker Compose |
| Testing | Pytest |

## Key Features

- Multiple machine learning and deep learning models
- Historical stock market data analysis
- Walk-forward model validation
- Backtesting with transaction costs
- REST API for analytics and predictions
- Interactive React dashboard
- Docker-based deployment
- Automated tests

## Project Purpose

This project demonstrates practical experience in:

- Machine Learning and Deep Learning
- Backend API development
- Frontend development
- Database design and migrations
- Docker-based application deployment
- Software testing and evaluation

## Disclaimer

StockSense AI is an educational and research project. Its predictions and analytics are not financial advice or guarantees of future market performance.

## Author

**Suleiman Osman Dahir**

Computer Science graduate | Aspiring Software & Cloud Engineer

GitHub: [@suleimanbarhad-afk](https://github.com/suleimanbarhad-afk)
