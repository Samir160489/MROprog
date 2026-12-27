"""Centralized, fail-closed authorization policy evaluation.

Policy composition:
* Direct user role assignments and active group memberships are independent
  grant paths.
* Membership in a role group includes roles in that group and descendants.
* A grant scope is the intersection of assignment/membership scope and the
  permission's own scope. Conflicting scopes produce no grant.
* Explicit deny wins over every matching allow; absence of an allow is deny.
* Expired, inactive, disabled, malformed or unknown policy data grants nothing.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import (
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
from .rbac import expand_group_roles, intersect_scopes


def _as_utc(value: datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


def assignment_is_active(assignment: Any, now: datetime | None = None) -> bool:
    now = _as_utc(now or datetime.now(timezone.utc))
    if not getattr(assignment, "is_active", True):
        return False
    start = getattr(assignment, "valid_from", None)
    end = getattr(assignment, "valid_until", None)
    if start and _as_utc(start) > now:
        return False
    if end and _as_utc(end) <= now:
        return False
    return True


def _decode_scope(value: str | dict[str, Any] | None) -> dict[str, Any] | None:
    if value is None or value == "":
        return {}
    if isinstance(value, dict):
        decoded = value
    else:
        try:
            decoded = json.loads(value)
        except (TypeError, ValueError):
            return None
    if not isinstance(decoded, dict):
        return None
    # Keep scopes flat and JSON scalar/list based. Unknown structures fail closed.
    for key, expected in decoded.items():
        if not isinstance(key, str) or not key:
            return None
        if isinstance(expected, list):
            if not expected or any(isinstance(item, (dict, list)) for item in expected):
                return None
        elif isinstance(expected, (dict, list)):
            return None
    return decoded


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


@dataclass(frozen=True)
class AuthorizationDecision:
    permission: str
    allowed: bool
    reason: str
    matching_grants: tuple[dict[str, Any], ...]


def resolve_effective_grants(
    db: Session,
    user_id: int,
    *,
    now: datetime | None = None,
) -> list[dict[str, Any]]:
    """Build the user's active, scope-constrained permission grants.

    The result includes allow and deny grants with provenance. It is suitable
    for policy evaluation and later "why can/cannot this user?" diagnostics.
    """
    instant = _as_utc(now or datetime.now(timezone.utc))
    user = db.get(UserAccount, user_id)
    if user is None or not user.is_active:
        return []

    role_sources: list[tuple[int, dict[str, Any], str]] = []
    assignments = db.scalars(
        select(UserRoleAssignment).where(UserRoleAssignment.user_id == user_id)
    ).all()
    for assignment in assignments:
        if not assignment_is_active(assignment, instant):
            continue
        scope = _decode_scope(assignment.scope_json)
        if scope is not None:
            role_sources.append((assignment.role_id, scope, f"user_role_assignment:{assignment.id}"))

    memberships = db.scalars(
        select(UserGroupMembership).where(UserGroupMembership.user_id == user_id)
    ).all()
    active_memberships = [
        membership for membership in memberships
        if assignment_is_active(membership, instant)
    ]
    if active_memberships:
        groups = db.scalars(select(RoleGroup).where(RoleGroup.is_active.is_(True))).all()
        group_ids = {group.id for group in groups}
        children: dict[int, set[int]] = {}
        for group in groups:
            if group.parent_id is not None and group.parent_id in group_ids:
                children.setdefault(group.parent_id, set()).add(group.id)
        group_role_rows = db.scalars(select(RoleGroupRole)).all()
        group_roles: dict[int, set[int]] = {}
        for row in group_role_rows:
            if row.group_id in group_ids:
                group_roles.setdefault(row.group_id, set()).add(row.role_id)
        for membership in active_memberships:
            if membership.group_id not in group_ids:
                continue
            scope = _decode_scope(membership.scope_json)
            if scope is None:
                continue
            inherited_roles = expand_group_roles(membership.group_id, group_roles, children)
            for role_id in inherited_roles:
                role_sources.append((
                    role_id, scope, f"user_group_membership:{membership.id}"
                ))

    if not role_sources:
        return []
    role_ids = {role_id for role_id, _, _ in role_sources}
    roles = {
        role.id: role
        for role in db.scalars(select(Role).where(
            Role.id.in_(role_ids), Role.is_active.is_(True)
        )).all()
    }
    role_sources = [source for source in role_sources if source[0] in roles]
    if not role_sources:
        return []

    role_permissions = db.scalars(
        select(RolePermission).where(RolePermission.role_id.in_(roles))
    ).all()
    permission_ids = {row.permission_id for row in role_permissions}
    role_bundles = db.scalars(
        select(RoleBundle).where(RoleBundle.role_id.in_(roles))
    ).all()
    bundle_ids = {row.bundle_id for row in role_bundles}
    if bundle_ids:
        active_bundles = {
            bundle.id for bundle in db.scalars(select(PermissionBundle).where(
                PermissionBundle.id.in_(bundle_ids),
                PermissionBundle.is_active.is_(True),
            )).all()
        }
        if active_bundles:
            permission_ids.update(db.scalars(
                select(BundlePermission.permission_id).where(
                    BundlePermission.bundle_id.in_(active_bundles)
                )
            ).all())

    permissions = {
        permission.id: permission.code
        for permission in db.scalars(select(Permission).where(
            Permission.id.in_(permission_ids)
        )).all()
    } if permission_ids else {}

    grants: list[dict[str, Any]] = []
    for role_id, source_scope, source in role_sources:
        for row in role_permissions:
            if row.role_id != role_id or row.permission_id not in permissions:
                continue
            effect = row.effect.lower()
            if effect not in {"allow", "deny"}:
                continue
            permission_scope = _decode_scope(row.scope_json)
            if permission_scope is None:
                continue
            combined_scope = intersect_scopes((source_scope, permission_scope))
            if combined_scope is None:
                continue
            grants.append({
                "permission": permissions[row.permission_id],
                "effect": effect,
                "scope": combined_scope,
                "source": source,
                "role_id": role_id,
            })

        # Bundles are additive allows. They cannot encode or override a deny.
        for role_bundle in role_bundles:
            if role_bundle.role_id != role_id or role_bundle.bundle_id not in bundle_ids:
                continue
            bundle = db.get(PermissionBundle, role_bundle.bundle_id)
            if bundle is None or not bundle.is_active:
                continue
            bundle_permission_ids = db.scalars(
                select(BundlePermission.permission_id).where(
                    BundlePermission.bundle_id == bundle.id
                )
            ).all()
            for permission_id in bundle_permission_ids:
                code = permissions.get(permission_id)
                if code is not None:
                    grants.append({
                        "permission": code,
                        "effect": "allow",
                        "scope": source_scope,
                        "source": f"{source}/bundle:{bundle.code}",
                        "role_id": role_id,
                    })
    return grants


def authorize(
    db: Session,
    user_id: int,
    permission: str,
    context: dict[str, Any] | None = None,
    *,
    now: datetime | None = None,
) -> AuthorizationDecision:
    grants = resolve_effective_grants(db, user_id, now=now)
    matching = tuple(
        grant for grant in grants
        if grant["permission"] == permission
        and scope_allows(grant["scope"], context)
    )
    denied = any(grant["effect"] == "deny" for grant in matching)
    allowed = not denied and any(grant["effect"] == "allow" for grant in matching)
    reason = "explicit_deny" if denied else ("matched_allow" if allowed else "default_deny")
    return AuthorizationDecision(permission, allowed, reason, matching)
