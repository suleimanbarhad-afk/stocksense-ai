"""Integration tests for experiment persistence."""
from fastapi.testclient import TestClient

from app.main import create_app


def test_list_models_returns_array():
    with TestClient(create_app()) as client:
        r = client.get("/models")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_nonexistent_experiment_returns_404():
    with TestClient(create_app()) as client:
        r = client.get("/models/does-not-exist-12345")
    assert r.status_code == 404


def test_backtests_list_returns_array():
    with TestClient(create_app()) as client:
        r = client.get("/backtests")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_nonexistent_backtest_returns_404():
    with TestClient(create_app()) as client:
        r = client.get("/backtests/does-not-exist-12345")
    assert r.status_code == 404