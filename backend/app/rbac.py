from collections.abc import Iterable
from typing import Any


def intersect_scopes(scopes: Iterable[dict[str, Any]]) -> dict[str, Any] | None:
    """Return the restrictive intersection; None means the scopes conflict.

    A missing attribute is unrestricted. A present attribute is a constraint.
    """
    result: dict[str, Any] = {}
    for scope in scopes:
        for key, value in (scope or {}).items():
            values = set(value) if isinstance(value, list) else {value}
            if key not in result:
                result[key] = sorted(values, key=str) if isinstance(value, list) else value
                continue
            current = set(result[key]) if isinstance(result[key], list) else {result[key]}
            common = current.intersection(values)
            if not common:
                return None
            result[key] = sorted(common, key=str) if len(common) > 1 or isinstance(value, list) else next(iter(common))
    return result


def expand_group_roles(group_id: int, group_roles: dict[int, set[int]],
                       child_groups: dict[int, set[int]]) -> set[int]:
    """Resolve roles from nested groups; repeated nodes are ignored to prevent loops."""
    roles: set[int] = set()
    visited: set[int] = set()
    pending = [group_id]
    while pending:
        current = pending.pop()
        if current in visited:
            continue
        visited.add(current)
        roles.update(group_roles.get(current, set()))
        pending.extend(child_groups.get(current, set()) - visited)
    return roles
