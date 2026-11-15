from pydantic import BaseModel, Field


class TrainRequest(BaseModel):
    symbol: str = Field(..., min_length=1, max_length=16)
    model_type: str = Field(...)
    horizon: int = Field(1, ge=1, le=30)
    seed: int = 42


class MetricsOut(BaseModel):
    mae: float
    mse: float
    rmse: float
    r2: float
    directional_accuracy: float
    num_test_rows: int


class ComparisonOut(BaseModel):
    rmse_improvement_pct: float
    mae_improvement_pct: float
    direction_improvement_pts: float
    beats_baseline: bool


class TrainResponse(BaseModel):
    experiment_id: str
    symbol: str
    model_type: str
    horizon: int
    metrics: MetricsOut
    baseline_metrics: MetricsOut
    comparison: ComparisonOut
    artifact_path: str | None
    trained_at: str


class AvailableModelsResponse(BaseModel):
    models: list[str]