"""Return the computed feature matrix for a symbol."""
import pandas as pd
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.db.models import HistoricalPrice, Stock
from app.db.session import get_db
from app.domain.data.preprocessor import Preprocessor
from app.domain.features.builder import FEATURE_SET_VERSION, FeatureBuilder

router = APIRouter(prefix="/stocks", tags=["features"])


def _load_history(db: Session, symbol: str) -> pd.DataFrame:
    stock = db.scalar(select(Stock).where(Stock.symbol == symbol.upper()))
    if stock is None:
        raise NotFoundError(f"Stock '{symbol}' not found.")
    rows = db.scalars(
        select(HistoricalPrice)
        .where(HistoricalPrice.stock_id == stock.id)
        .order_by(HistoricalPrice.timestamp.asc())
    ).all()
    return pd.DataFrame(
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


@router.get("/{symbol}/features")
def get_features(
    symbol: str,
    limit: int = Query(20, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    """Return the most recent N rows of the feature matrix."""
    df = _load_history(db, symbol)
    cleaned, _ = Preprocessor().prepare(df)
    fm = FeatureBuilder().build(cleaned)
    tail = fm.features.tail(limit)
    return {
        "symbol": symbol.upper(),
        "version": FEATURE_SET_VERSION,
        "num_features": fm.features.shape[1],
        "num_rows_returned": len(tail),
        "feature_names": list(fm.features.columns),
        "rows": [
            {"timestamp": idx.isoformat(), **row.to_dict()}
            for idx, row in tail.iterrows()
        ],
    }