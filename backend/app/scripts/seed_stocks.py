"""Seed the stocks table with common tickers and metadata.

Run once with:  docker compose exec api python -m app.scripts.seed_stocks
"""
from sqlalchemy import select

from app.db.models import Stock
from app.db.session import SessionLocal

SEED_STOCKS = [
    {"symbol": "AAPL", "name": "Apple Inc.", "exchange": "NASDAQ", "sector": "Technology", "currency": "USD"},
    {"symbol": "MSFT", "name": "Microsoft Corp.", "exchange": "NASDAQ", "sector": "Technology", "currency": "USD"},
    {"symbol": "GOOGL", "name": "Alphabet Inc. Class A", "exchange": "NASDAQ", "sector": "Technology", "currency": "USD"},
    {"symbol": "AMZN", "name": "Amazon.com Inc.", "exchange": "NASDAQ", "sector": "Consumer Discretionary", "currency": "USD"},
    {"symbol": "NVDA", "name": "NVIDIA Corp.", "exchange": "NASDAQ", "sector": "Technology", "currency": "USD"},
    {"symbol": "TSLA", "name": "Tesla Inc.", "exchange": "NASDAQ", "sector": "Consumer Discretionary", "currency": "USD"},
    {"symbol": "META", "name": "Meta Platforms Inc.", "exchange": "NASDAQ", "sector": "Technology", "currency": "USD"},
    {"symbol": "JPM", "name": "JPMorgan Chase & Co.", "exchange": "NYSE", "sector": "Financials", "currency": "USD"},
    {"symbol": "V", "name": "Visa Inc.", "exchange": "NYSE", "sector": "Financials", "currency": "USD"},
    {"symbol": "JNJ", "name": "Johnson & Johnson", "exchange": "NYSE", "sector": "Healthcare", "currency": "USD"},
    {"symbol": "WMT", "name": "Walmart Inc.", "exchange": "NYSE", "sector": "Consumer Staples", "currency": "USD"},
    {"symbol": "XOM", "name": "Exxon Mobil Corp.", "exchange": "NYSE", "sector": "Energy", "currency": "USD"},
]


def main():
    db = SessionLocal()
    try:
        created, updated = 0, 0
        for data in SEED_STOCKS:
            existing = db.scalar(select(Stock).where(Stock.symbol == data["symbol"]))
            if existing is None:
                db.add(Stock(**data))
                created += 1
            else:
                for k, v in data.items():
                    if k != "symbol":
                        setattr(existing, k, v)
                updated += 1
        db.commit()
        print(f"✓ Seeded: {created} created, {updated} updated")
    finally:
        db.close()


if __name__ == "__main__":
    main()