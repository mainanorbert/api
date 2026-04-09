"""Engine and session factory for SQLAlchemy."""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings


def create_engine_and_session_factory(settings: Settings):
    """Create SQLAlchemy engine and session factory from settings."""
    connect_args = {}
    if settings.database_url.startswith("sqlite"):
        connect_args["check_same_thread"] = False

    engine = create_engine(settings.database_url, connect_args=connect_args)
    factory = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return engine, factory


def get_db_session() -> Generator[Session, None, None]:
    """Yield a DB session (for FastAPI Depends)."""
    from app.deps import get_settings

    settings = get_settings()
    _, SessionLocal = create_engine_and_session_factory(settings)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()