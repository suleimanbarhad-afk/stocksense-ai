"""Admin-only database statistics and index health."""
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.session import get_db

router = APIRouter(prefix="/admin", tags=["admin"])

SAFE_TABLES = ("stocks", "historical_prices", "model_experiments", "backtest_results")


@router.get("/db-stats")
def db_stats(db: Session = Depends(get_db)):
    tables = {}
    for name in SAFE_TABLES:
        try:
            row = db.execute(
                text(
                    "SELECT n_live_tup AS row_count, "
                    "       COALESCE(pg_size_pretty(pg_total_relation_size(to_regclass(:tbl))), 'N/A') AS size "
                    "FROM pg_stat_user_tables WHERE relname = :tbl"
                ),
                {"tbl": name},
            ).first()
            tables[name] = {
                "rows": int(row.row_count) if row and row.row_count is not None else 0,
                "size": row.size if row else "N/A",
            }
        except Exception as exc:
            tables[name] = {"error": str(exc)}

    try:
        index_rows = db.execute(
            text(
                "SELECT indexrelname AS name, "
                "       COALESCE(idx_scan, 0) AS scans, "
                "       COALESCE(pg_size_pretty(pg_relation_size(indexrelid)), 'N/A') AS size "
                "FROM pg_stat_user_indexes ORDER BY idx_scan DESC NULLS LAST"
            )
        ).fetchall()
    except Exception:
        index_rows = []

    return {
        "tables": tables,
        "indexes": [
            {"name": r.name, "scans": int(r.scans or 0), "size": r.size}
            for r in index_rows
        ],
    }


@router.post("/explain-history")
def explain_history(symbol: str, db: Session = Depends(get_db)):
    stock = db.execute(
        text("SELECT id FROM stocks WHERE symbol = :s"), {"s": symbol.upper()}
    ).first()
    if stock is None:
        return {"error": f"Symbol {symbol} not found"}
    try:
        plan = db.execute(
            text(
                "EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) "
                "SELECT * FROM historical_prices "
                "WHERE stock_id = :sid ORDER BY timestamp DESC LIMIT 250"
            ),
            {"sid": stock.id},
        ).scalar()
        first = plan[0] if isinstance(plan, list) else plan
        return {
            "symbol": symbol.upper(),
            "plan": first,
            "index_used": "ix_price_stock_ts" in str(first),
        }
    except Exception as exc:
        return {"error": str(exc)}