from pydantic import BaseModel, Field


class FoldOut(BaseModel):
    fold: int
    train_rows: int
    test_rows: int
    train_start: str
    train_end: str
    test_start: str
    test_end: str
    rmse: float
    mae: float
    r2: float
    directional_accuracy: float


class AggregateOut(BaseModel):
    rmse_mean: float
    rmse_std: float
    mae_mean: float
    mae_std: float
    r2_mean: float
    r2_std: float
    directional_accuracy_mean: float
    directional_accuracy_std: float


class WalkForwardResponse(BaseModel):
    symbol: str
    model_type: str
    horizon: int
    n_folds: int
    folds: list[FoldOut]
    aggregate: AggregateOut


class WalkForwardRequest(BaseModel):
    symbol: str = Field(..., min_length=1, max_length=16)
    model_type: str
    horizon: int = Field(1, ge=1, le=30)
    n_folds: int = Field(5, ge=2, le=10)