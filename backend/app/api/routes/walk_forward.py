"""Walk-forward validation endpoint."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.walk_forward import WalkForwardRequest, WalkForwardResponse
from app.services.walk_forward_service import WalkForwardService

router = APIRouter(prefix="/models", tags=["walk-forward"])


@router.post("/walk-forward", response_model=WalkForwardResponse)
def run_walk_forward(payload: WalkForwardRequest, db: Session = Depends(get_db)):
    try:
        return WalkForwardService(db).run(
            symbol=payload.symbol,
            model_type=payload.model_type,
            horizon=payload.horizon,
            n_folds=payload.n_folds,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc