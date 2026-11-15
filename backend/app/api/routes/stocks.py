from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.db.models import HistoricalPrice, Stock
from app.db.session import get_db
from app.schemas.stock import IngestRequest, IngestResponse, PriceBar, StockOut
from app.services.data_ingestion import DataIngestionService

router = APIRouter(prefix="/stocks", tags=["stocks"])


@router.get("", response_model=list[StockOut])
def list_stocks(db: Session = Depends(get_db)):
    return db.scalars(select(Stock).order_by(Stock.symbol)).all()


@router.post("/ingest", response_model=IngestResponse)
def ingest_stock(payload: IngestRequest, db: Session = Depends(get_db)):
    return DataIngestionService(db).ingest(
        payload.symbol, period=payload.period, interval=payload.interval
    )


@router.get("/{symbol}/history", response_model=list[PriceBar])
def get_history(
    symbol: str,
    limit: int = Query(200, ge=1, le=5000),
    db: Session = Depends(get_db),
):
    stock = db.scalar(select(Stock).where(Stock.symbol == symbol.upper()))
    if stock is None:
        raise NotFoundError(f"Stock '{symbol}' not found. Try POST /stocks/ingest first.")

    rows = db.scalars(
        select(HistoricalPrice)
        .where(HistoricalPrice.stock_id == stock.id)
        .order_by(HistoricalPrice.timestamp.desc())
        .limit(limit)
    ).all()
    return list(reversed(rows))