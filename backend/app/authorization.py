from datetime import datetime, timezone
from typing import Any


def assignment_is_active(assignment: Any, now: datetime | None = None) -> bool:
    now = now or datetime.now(timezone.utc)
    if not getattr(assignment, "is_active", True):
        return False
    start = getattr(assignment, "valid_from", None)
    end = getattr(assignment, "valid_until", None)
    if start and start > now:
        return False
    if end and end <= now:
        return False
    return True


def scope_allows(scope: dict[str, Any] | None, context: dict[str, Any] | None) -> bool:
    scope = scope or {}
    context = context or {}
    for key, expected in scope.items():
        if key not in context:
            return False
        actual = context[key]
        if isinstance(expected, list):
            if actual not in expected:
                return False
        elif actual != expected:
            return False
    return True


def permission_decision(grants: list[dict[str, Any]], permission: str,
                        context: dict[str, Any] | None = None) -> bool:
    matched = [
        grant for grant in grants
        if grant.get("permission") == permission
        and assignment_is_active(grant)
        and scope_allows(grant.get("scope"), context)
    ]
    if any(grant.get("effect") == "deny" for grant in matched):
        return False
    return any(grant.get("effect") == "allow" for grant in matched)
