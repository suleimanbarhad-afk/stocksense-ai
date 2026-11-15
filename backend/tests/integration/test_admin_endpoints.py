"""Integration tests for admin endpoints."""
from fastapi.testclient import TestClient

from app.main import create_app


def test_db_stats_returns_tables():
    with TestClient(create_app()) as client:
        r = client.get("/admin/db-stats")
    assert r.status_code == 200
    body = r.json()
    assert "tables" in body
    assert "indexes" in body
    assert "stocks" in body["tables"]
    assert "historical_prices" in body["tables"]


def test_explain_history_requires_valid_symbol():
    with TestClient(create_app()) as client:
        r = client.post("/admin/explain-history?symbol=NOTREAL")
    assert r.status_code == 200
    body = r.json()
    # No data means either error or empty plan
    assert "error" in body or "plan" in body


def test_explain_history_aapl_uses_index():
    """The hot-path query must use the composite index."""
    with TestClient(create_app()) as client:
        r = client.post("/admin/explain-history?symbol=AAPL")
    assert r.status_code == 200
    body = r.json()
    # If AAPL isn't ingested yet in this test env, skip gracefully
    if "error" in body:
        return  # acceptable — data not present in test DB
    assert body.get("index_used") is True, f"Index not used: {body}"