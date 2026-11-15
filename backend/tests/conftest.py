import os

os.environ.setdefault("APP_ENV", "test")
os.environ.setdefault("SECRET_KEY", "test-secret-key-that-is-long-enough-for-hs256")
os.environ.setdefault("DATABASE_URL", "sqlite:///./test.db")

import pytest
from fastapi.testclient import TestClient
from app.main import create_app

@pytest.fixture(scope="session")
def app():
    return create_app()

@pytest.fixture()
def client(app):
    with TestClient(app) as c:
        yield c