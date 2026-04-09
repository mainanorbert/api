"""FastAPI application factory."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from contextlib import asynccontextmanager
from sqlalchemy import create_engine

from sqlalchemy import inspect, text
from sqlalchemy.exc import OperationalError

from app.api.routes import health, stream, subscription
from app.core.config import Settings

from app.db.models import Base


def ensure_daily_usage_plan_type_column(engine) -> None:
    """Add plan_type to daily_usage when upgrading an existing SQLite database."""
    insp = inspect(engine)
    if not insp.has_table("daily_usage"):
        return
    cols = {c["name"] for c in insp.get_columns("daily_usage")}
    if "plan_type" in cols:
        return
    try:
        with engine.begin() as conn:
            conn.execute(
                text(
                    "ALTER TABLE daily_usage ADD COLUMN plan_type "
                    "VARCHAR(128) NOT NULL DEFAULT 'free'"
                )
            )
    except OperationalError:
        pass


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create DB tables on startup."""
    settings = Settings()
    connect_args = {}
    if settings.database_url.startswith("sqlite"):
        connect_args["check_same_thread"] = False
    engine = create_engine(settings.database_url, connect_args=connect_args)
    Base.metadata.create_all(bind=engine)
    ensure_daily_usage_plan_type_column(engine)
    yield


def _parse_cors_origins(value: str) -> list[str]:
    """Turn a CORS origins env string into a list of allowed origins."""
    stripped = value.strip()
    if stripped == "*":
        return ["*"]
    return [part.strip() for part in stripped.split(",") if part.strip()]


def create_app(settings: Settings | None = None) -> FastAPI:
    """
    Build and configure the FastAPI application.

    Args:
        settings: Optional settings override (used mainly in tests).

    Returns:
        Configured FastAPI instance with routers and middleware.
    """
    resolved = settings or Settings()
    app = FastAPI(lifespan=lifespan)
    origins = _parse_cors_origins(resolved.cors_origins)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router)
    app.include_router(stream.router)
    app.include_router(subscription.router, prefix="/api")

    return app