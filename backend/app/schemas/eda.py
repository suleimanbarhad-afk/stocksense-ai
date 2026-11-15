from typing import Any
from pydantic import BaseModel


class PreprocessingReportOut(BaseModel):
    original_rows: int
    final_rows: int
    duplicates_removed: int
    non_positive_removed: int
    gaps_filled: int
    outliers_capped: int
    first_date: str | None
    last_date: str | None


class EDASummary(BaseModel):
    rows: int
    first_date: str
    last_date: str
    first_close: float
    last_close: float
    total_return_pct: float
    price_stats: dict[str, float]
    returns_stats: dict[str, float]
    volume_stats: dict[str, float]
    distribution: dict[str, float]


class SplitBoundaries(BaseModel):
    train: dict[str, Any]
    validation: dict[str, Any]
    test: dict[str, Any]