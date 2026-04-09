"""ORM models for usage tracking."""

import datetime

from sqlalchemy import Date, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Declarative base for all models."""

    pass


class DailyUsage(Base):
    """Per-user request count for a calendar day."""

    __tablename__ = "daily_usage"

    user_id: Mapped[str] = mapped_column(String(255), primary_key=True)
    day: Mapped[datetime.date] = mapped_column(Date, primary_key=True)
    request_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    plan_type: Mapped[str] = mapped_column(
        String(128),
        nullable=False,
        default="free",
        server_default="free",
    )