from fastapi.testclient import TestClient
from app.main import create_app

def test_health_returns_ok():
    with TestClient(create_app()) as client:
        r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["app"] == "StockSense AI"

def test_root_lists_docs():
    with TestClient(create_app()) as client:
        r = client.get("/")
    assert r.status_code == 200
    assert r.json()["docs"] == "/docs"

def test_request_id_header_is_returned():
    with TestClient(create_app()) as client:
        r = client.get("/health")
    assert "x-request-id" in r.headers