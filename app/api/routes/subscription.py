"""Subscription sync: Clerk billing mirrored into daily_usage.plan_type."""

import os
from typing import Annotated, Any

from clerk_backend_api import Clerk
from fastapi import APIRouter, Depends
from fastapi_clerk_auth import HTTPAuthorizationCredentials  # type: ignore
from sqlalchemy.orm import Session

from app.db.session import get_db_session
from app.db.usage import sync_daily_usage_plan
from app.deps import clerk_bearer
from app.services.clerk_subscription import (
    get_user_plan,
    has_generator_access,
)

router = APIRouter(tags=["subscription"])


@router.get("/subscription/sync")
def sync_subscription(
    _credentials: Annotated[HTTPAuthorizationCredentials, Depends(clerk_bearer)],
    db: Annotated[Session, Depends(get_db_session)],
) -> dict[str, Any]:
    """
    Pull the user's Clerk billing subscription, store plan_type on today's daily_usage row,
    and return plan metadata for the client gate.
    """
    user_id = _credentials.decoded.get("sub")
    if not user_id:
        return {
            "plan_slug": "free",
            "plan_name": "Free",
            "is_active": False,
            "has_generator_access": False,
        }

    clerk = Clerk(bearer_auth=os.getenv("CLERK_SECRET_KEY"))
    subscription = clerk.users.get_billing_subscription(user_id=user_id)
    plan = get_user_plan(subscription)
    plan_slug = str(plan.get("plan_slug") or "free")

    sync_daily_usage_plan(db, user_id, plan_slug)

    return {
        "plan_slug": plan_slug,
        "plan_name": plan.get("plan_name"),
        "is_active": plan.get("is_active"),
        "is_trialing": plan.get("is_trialing"),
        "status": plan.get("status"),
        "has_generator_access": has_generator_access(subscription),
    }
