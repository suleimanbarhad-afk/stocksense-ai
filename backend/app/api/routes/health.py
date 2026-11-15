"""Health and readiness endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import engine, get_db

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict:
    settings = get_settings()
    return {
        "status": "ok",
        "app": settings.app_name,
        "environment": settings.app_env,
    }


@router.get("/health/db")
def health_db(db: Session = Depends(get_db)) -> dict:
    """Full readiness check: connectivity, pool status, table counts."""
    try:
        db.execute(text("SELECT 1"))
        pool = engine.pool
        stats = {
            "status": "ok",
            "database": "reachable",
            "pool": {
                "size": pool.size(),
                "checked_in": pool.checkedin(),
                "checked_out": pool.checkedout(),
                "overflow": pool.overflow(),
            },
            "tables": {},
        }
        for table in (
            "stocks",
            "historical_prices",
            "model_experiments",
            "backtest_results",
            "predictions",
        ):
            try:
                count = db.scalar(text(f"SELECT COUNT(*) FROM {table}"))  # noqa: S608
                stats["tables"][table] = int(count or 0)
            except Exception:
                stats["tables"][table] = "unavailable"
        return stats
    except Exception as exc:  # noqa: BLE001
        return {"status": "error", "database": "unreachable", "detail": str(exc)}