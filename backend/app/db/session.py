"""SQLAlchemy engine + session factory (production-tuned)."""
from collections.abc import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings

_settings = get_settings()

engine = create_engine(
    _settings.database_url,
    pool_size=10,              # base connections
    max_overflow=20,           # burst connections
    pool_pre_ping=True,        # validate connection before use (handles restarts)
    pool_recycle=3600,         # recycle connections every hour
    pool_timeout=30,           # seconds to wait for a connection
    future=True,
    echo=False,
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
    class_=Session,
)


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency that yields a session and always closes it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()