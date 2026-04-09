"""Daily request quota helpers."""

import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import DailyUsage


def sync_daily_usage_plan(
    session: Session,
    user_id: str,
    plan_slug: str,
    *,
    day: datetime.date | None = None,
) -> None:
    """
    Upsert today's daily_usage row and set plan_type from Clerk (request_count unchanged).
    """
    d = day or datetime.date.today()
    row = session.execute(
        select(DailyUsage).where(DailyUsage.user_id == user_id, DailyUsage.day == d)
    ).scalar_one_or_none()

    if row is None:
        session.add(
            DailyUsage(
                user_id=user_id,
                day=d,
                request_count=0,
                plan_type=plan_slug,
            )
        )
    else:
        row.plan_type = plan_slug
    session.commit()


def consume_daily_request(
    session: Session,
    user_id: str,
    *,
    day: datetime.date | None = None,
    daily_limit: int = 10,
) -> bool:
    """
    If the user is under the daily limit, increment count and return True.
    If already at or over the limit, return False (do not increment).
    """
    d = day or datetime.date.today()
    row = session.execute(
        select(DailyUsage).where(DailyUsage.user_id == user_id, DailyUsage.day == d)
    ).scalar_one_or_none()

    if row is None:
        session.add(
            DailyUsage(
                user_id=user_id,
                day=d,
                request_count=1,
                plan_type="free",
            )
        )
        session.commit()
        return True

    if row.request_count >= daily_limit:
        return False

    row.request_count += 1
    session.commit()
    return True


def get_daily_count(
    session: Session,
    user_id: str,
    *,
    day: datetime.date | None = None,
) -> int:
    """Return current count for user/day (0 if no row)."""
    d = day or datetime.date.today()
    row = session.execute(
        select(DailyUsage).where(DailyUsage.user_id == user_id, DailyUsage.day == d)
    ).scalar_one_or_none()
    return row.request_count if row else 0