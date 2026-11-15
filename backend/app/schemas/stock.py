from datetime import datetime
from pydantic import BaseModel, ConfigDict


class StockOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    symbol: str
    name: str | None
    exchange: str | None
    sector: str | None
    currency: str
    is_active: bool
    created_at: datetime


class PriceBar(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    adj_close: float | None
    volume: int


class IngestRequest(BaseModel):
    symbol: str
    period: str = "5y"
    interval: str = "1d"


class IngestResponse(BaseModel):
    symbol: str
    inserted: int
    total_bars: int