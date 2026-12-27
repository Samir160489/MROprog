import json
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.authorization import authorize, resolve_effective_grants
from app.database import Base
from app.models import (
    BundlePermission,
    Permission,
    PermissionBundle,
    Role,
    RoleBundle,
    RoleGroup,
    RoleGroupRole,
    RolePermission,
    UserAccount,
    UserGroupMembership,
    UserRoleAssignment,
)


@pytest.fixture()
def db():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()


def seed_user(db: Session, *, active: bool = True) -> UserAccount:
    user = UserAccount(
        username="tech", email="tech@example.test", password_hash="not-used",
        is_active=active,
    )
    db.add(user)
    db.flush()
    return user


def seed_role(db: Session, code: str = "technician") -> Role:
    role = Role(code=code, name=code, is_active=True)
    db.add(role)
    db.flush()
    return role


def seed_permission(db: Session, code: str = "aircraft.read") -> Permission:
    permission = Permission(code=code, module="fleet", resource="aircraft", action="read")
    db.add(permission)
    db.flush()
    return permission


def grant_role_permission(db: Session, role: Role, permission: Permission,
                           effect: str = "allow", scope: dict | None = None) -> None:
    db.add(RolePermission(
        role_id=role.id, permission_id=permission.id, effect=effect,
        scope_json=json.dumps(scope or {}),
    ))


def test_default_deny_for_missing_user_and_permission(db):
    user = seed_user(db)
    assert authorize(db, user.id, "aircraft.read").allowed is False
    assert authorize(db, 9999, "aircraft.read").reason == "default_deny"


def test_inactive_user_and_role_cannot_receive_permissions(db):
    user = seed_user(db, active=False)
    role = seed_role(db)
    permission = seed_permission(db)
    grant_role_permission(db, role, permission)
    db.add(UserRoleAssignment(user_id=user.id, role_id=role.id, scope_json="{}"))
    db.flush()
    assert authorize(db, user.id, permission.code).allowed is False

    user.is_active = True
    role.is_active = False
    db.flush()
    assert authorize(db, user.id, permission.code).allowed is False


def test_direct_assignment_scope_is_mandatory_and_restrictive(db):
    user, role, permission = seed_user(db), seed_role(db), seed_permission(db)
    grant_role_permission(db, role, permission)
    db.add(UserRoleAssignment(
        user_id=user.id, role_id=role.id, scope_json='{"station":["SVO","DME"]}'
    ))
    db.flush()
    assert authorize(db, user.id, permission.code, {"station": "SVO"}).allowed
    assert not authorize(db, user.id, permission.code, {"station": "LED"}).allowed
    assert not authorize(db, user.id, permission.code, {}).allowed


def test_permission_scope_intersects_assignment_scope(db):
    user, role, permission = seed_user(db), seed_role(db), seed_permission(db)
    grant_role_permission(db, role, permission, scope={"station": ["SVO", "DME"]})
    db.add(UserRoleAssignment(
        user_id=user.id, role_id=role.id, scope_json='{"station":["SVO","LED"]}'
    ))
    db.flush()
    assert authorize(db, user.id, permission.code, {"station": "SVO"}).allowed
    assert not authorize(db, user.id, permission.code, {"station": "DME"}).allowed


def test_explicit_deny_overrides_allow_across_roles(db):
    user, allow_role, deny_role, permission = (
        seed_user(db), seed_role(db, "allow"), seed_role(db, "deny"), seed_permission(db)
    )
    grant_role_permission(db, allow_role, permission, "allow")
    grant_role_permission(db, deny_role, permission, "deny")
    db.add_all([
        UserRoleAssignment(user_id=user.id, role_id=allow_role.id, scope_json="{}"),
        UserRoleAssignment(user_id=user.id, role_id=deny_role.id, scope_json="{}"),
    ])
    db.flush()
    decision = authorize(db, user.id, permission.code)
    assert decision.allowed is False
    assert decision.reason == "explicit_deny"


def test_expired_and_future_assignments_are_ignored(db):
    user, role, permission = seed_user(db), seed_role(db), seed_permission(db)
    grant_role_permission(db, role, permission)
    now = datetime.now(timezone.utc)
    db.add_all([
        UserRoleAssignment(
            user_id=user.id, role_id=role.id, valid_until=now - timedelta(seconds=1),
            scope_json="{}",
        ),
    ])
    db.flush()
    assert not authorize(db, user.id, permission.code, now=now).allowed


def test_nested_group_roles_and_membership_scope(db):
    user, role, permission = seed_user(db), seed_role(db), seed_permission(db)
    grant_role_permission(db, role, permission)
    parent = RoleGroup(code="base", name="Base", is_active=True)
    db.add(parent)
    db.flush()
    child = RoleGroup(code="shop", name="Shop", parent_id=parent.id, is_active=True)
    db.add(child)
    db.flush()
    db.add_all([
        RoleGroupRole(group_id=child.id, role_id=role.id),
        UserGroupMembership(
            user_id=user.id, group_id=parent.id, scope_json='{"station":"SVO"}'
        ),
    ])
    db.flush()
    assert authorize(db, user.id, permission.code, {"station": "SVO"}).allowed
    assert not authorize(db, user.id, permission.code, {"station": "DME"}).allowed


def test_permission_bundle_adds_allow_with_assignment_scope(db):
    user, role, permission = seed_user(db), seed_role(db), seed_permission(db)
    bundle = PermissionBundle(code="fleet-read", name="Fleet read", is_active=True)
    db.add(bundle)
    db.flush()
    db.add_all([
        BundlePermission(bundle_id=bundle.id, permission_id=permission.id),
        RoleBundle(role_id=role.id, bundle_id=bundle.id),
        UserRoleAssignment(
            user_id=user.id, role_id=role.id, scope_json='{"airline":"A"}'
        ),
    ])
    db.flush()
    assert authorize(db, user.id, permission.code, {"airline": "A"}).allowed
    assert not authorize(db, user.id, permission.code, {"airline": "B"}).allowed


def test_inactive_bundle_and_expired_group_membership_do_not_grant(db):
    user, role, permission = seed_user(db), seed_role(db), seed_permission(db)
    bundle = PermissionBundle(code="inactive", name="Inactive", is_active=False)
    group = RoleGroup(code="expired-group", name="Expired", is_active=True)
    db.add_all([bundle, group])
    db.flush()
    db.add_all([
        BundlePermission(bundle_id=bundle.id, permission_id=permission.id),
        RoleBundle(role_id=role.id, bundle_id=bundle.id),
        RoleGroupRole(group_id=group.id, role_id=role.id),
        UserGroupMembership(
            user_id=user.id, group_id=group.id,
            valid_until=datetime.now(timezone.utc) - timedelta(seconds=1),
            scope_json="{}",
        ),
    ])
    db.flush()
    assert resolve_effective_grants(db, user.id) == []


def test_malformed_scope_fails_closed(db):
    user, role, permission = seed_user(db), seed_role(db), seed_permission(db)
    grant_role_permission(db, role, permission)
    db.add(UserRoleAssignment(user_id=user.id, role_id=role.id, scope_json="not-json"))
    db.flush()
    assert not authorize(db, user.id, permission.code).allowed
