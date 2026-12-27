from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from app.authorization import assignment_is_active, permission_decision, scope_allows


def test_default_deny_when_no_grant() -> None:
    assert permission_decision([], "aircraft.read") is False


def test_explicit_deny_overrides_allow() -> None:
    grants = [
        {"permission": "aircraft.read", "effect": "allow", "scope": {}},
        {"permission": "aircraft.read", "effect": "deny", "scope": {}},
    ]
    assert permission_decision(grants, "aircraft.read") is False


def test_scope_requires_matching_context() -> None:
    assert scope_allows({"station": "SVO"}, {}) is False
    assert scope_allows({"station": "SVO"}, {"station": "SVO"}) is True


def test_assignment_expiration() -> None:
    assignment = SimpleNamespace(
        is_active=True,
        valid_from=None,
        valid_until=datetime.now(timezone.utc) - timedelta(seconds=1),
    )
    assert assignment_is_active(assignment) is False
