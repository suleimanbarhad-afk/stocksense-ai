"""Read-only analytics endpoints that operate on stored historical data."""
import pandas as pd
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.db.models import HistoricalPrice, Stock
from app.db.session import get_db
from app.domain.data.preprocessor import Preprocessor
from app.domain.data.splitter import ChronologicalSplitter
from app.schemas.eda import EDASummary, SplitBoundaries
from app.services.eda import EDAService

router = APIRouter(prefix="/stocks", tags=["analytics"])


def _load_history(db: Session, symbol: str, limit: int) -> pd.DataFrame:
    stock = db.scalar(select(Stock).where(Stock.symbol == symbol.upper()))
    if stock is None:
        raise NotFoundError(f"Stock '{symbol}' not found. Ingest data first.")
    rows = db.scalars(
        select(HistoricalPrice)
        .where(HistoricalPrice.stock_id == stock.id)
        .order_by(HistoricalPrice.timestamp.asc())
        .limit(limit)
    ).all()
    if not rows:
        raise NotFoundError(f"No price data for {symbol}. Ingest first.")

    df = pd.DataFrame(
        [
            {
                "timestamp": r.timestamp,
                "open": float(r.open),
                "high": float(r.high),
                "low": float(r.low),
                "close": float(r.close),
                "adj_close": float(r.adj_close) if r.adj_close else float(r.close),
                "volume": int(r.volume),
            }
            for r in rows
        ]
    ).set_index("timestamp")
    return df


@router.get("/{symbol}/stats", response_model=EDASummary)
def stock_stats(
    symbol: str,
    limit: int = Query(5000, ge=30, le=20000),
    db: Session = Depends(get_db),
):
    df = _load_history(db, symbol, limit)
    cleaned, _ = Preprocessor().prepare(df)
    return EDAService().summary(cleaned)


@router.get("/{symbol}/split", response_model=SplitBoundaries)
def stock_split(
    symbol: str,
    limit: int = Query(5000, ge=100, le=20000),
    db: Session = Depends(get_db),
):
    df = _load_history(db, symbol, limit)
    cleaned, _ = Preprocessor().prepare(df)
    ts = ChronologicalSplitter().split(cleaned)
    return ts.boundaries()