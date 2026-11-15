"""Integration tests for stock + feature endpoints."""
from fastapi.testclient import TestClient

from app.main import create_app


def test_list_stocks_returns_array():
    with TestClient(create_app()) as client:
        r = client.get("/stocks")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_history_for_nonexistent_symbol_returns_404():
    with TestClient(create_app()) as client:
        r = client.get("/stocks/NOSUCHTICKER/history")
    assert r.status_code == 404


def test_features_for_nonexistent_symbol_returns_404():
    with TestClient(create_app()) as client:
        r = client.get("/stocks/NOSUCHTICKER/features")
    assert r.status_code == 404


def test_stats_for_nonexistent_symbol_returns_404():
    with TestClient(create_app()) as client:
        r = client.get("/stocks/NOSUCHTICKER/stats")
    assert r.status_code == 404


def test_walk_forward_missing_fields_returns_422():
    with TestClient(create_app()) as client:
        r = client.post("/models/walk-forward", json={})
    assert r.status_code == 422
