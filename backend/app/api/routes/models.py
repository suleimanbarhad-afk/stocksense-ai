"""Training and model-management endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.model import AvailableModelsResponse, TrainRequest, TrainResponse
from app.services.trainer import MODEL_REGISTRY, TrainerService

router = APIRouter(prefix="/models", tags=["models"])


@router.get("/available", response_model=AvailableModelsResponse)
def available_models():
    return AvailableModelsResponse(models=list(MODEL_REGISTRY.keys()))


@router.post("/train", response_model=TrainResponse)
def train_model(payload: TrainRequest, db: Session = Depends(get_db)):
    return TrainerService(db).train(
        symbol=payload.symbol,
        model_type=payload.model_type,
        horizon=payload.horizon,
        seed=payload.seed,
    )