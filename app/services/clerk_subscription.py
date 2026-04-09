"""Clerk billing subscription helpers shared by API routes."""

from __future__ import annotations

from typing import Any

# Plan slugs that may use the streaming generator (must align with Clerk products).
_GENERATOR_PLAN_SLUGS = frozenset(
    {
        "free_user",
        "gold_subscription",
        "silver_subscription",
    }
)


def get_subscription_plan_slugs(subscription: Any) -> list[str]:
    """
    Collect plan slugs from all subscription items on the Clerk subscription object.
    """
    if not subscription or not getattr(subscription, "subscription_items", None):
        return []
    slugs: list[str] = []
    for item in subscription.subscription_items:
        plan_obj = getattr(item, "plan", None)
        slug = getattr(plan_obj, "slug", None) if plan_obj else None
        if slug:
            slugs.append(str(slug))
    return slugs


def get_user_plan(subscription: Any) -> dict[str, Any]:
    """
    Safely extract plan information from a Clerk billing subscription response.
    """
    if not subscription or not subscription.subscription_items:
        return {
            "plan_slug": "free",
            "plan_name": "Free",
            "is_active": False,
            "is_trialing": False,
            "status": "none",
            "period_end": None,
        }

    item = subscription.subscription_items[0]
    plan_obj = getattr(item, "plan", None)

    if not plan_obj:
        return {
            "plan_slug": "free",
            "plan_name": "Free",
            "is_active": False,
            "is_trialing": False,
            "status": "none",
            "period_end": None,
        }

    status = getattr(subscription, "status", "inactive").lower()

    return {
        "plan_slug": getattr(plan_obj, "slug", "free"),
        "plan_name": getattr(plan_obj, "name", "Free"),
        "is_active": status in ["active", "trialing"],
        "is_trialing": status == "trialing",
        "status": status,
        "period_end": getattr(subscription, "period_end", None),
    }


def has_generator_access(subscription: Any) -> bool:
    """
    Return True if the user should see the idea generator (matches prior Protect intent).
    """
    if not subscription:
        return False
    status = getattr(subscription, "status", "inactive").lower()
    if status not in ("active", "trialing"):
        return False
    slugs = get_subscription_plan_slugs(subscription)
    if not slugs:
        return False
    return bool(_GENERATOR_PLAN_SLUGS.intersection(set(slugs)))
