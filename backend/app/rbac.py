from collections.abc import Iterable
from typing import Any


def intersect_scopes(scopes: Iterable[dict[str, Any]]) -> dict[str, Any] | None:
    """Return the restrictive intersection of flat attribute scopes.

    An omitted attribute is unrestricted. A scalar is an exact match; a list
    is an allow-list. None means that the constraints are mutually exclusive.
    """
    result: dict[str, Any] = {}
    for scope in scopes:
        for key, value in (scope or {}).items():
            values = set(value) if isinstance(value, list) else {value}
            if not values:
                return None
            if key not in result:
                result[key] = sorted(values, key=str) if isinstance(value, list) else value
                continue
            current_value = result[key]
            current = set(current_value) if isinstance(current_value, list) else {current_value}
            common = current.intersection(values)
            if not common:
                return None
            # Preserve allow-list representation if either input used a list.
            keep_list = isinstance(current_value, list) or isinstance(value, list)
            result[key] = sorted(common, key=str) if keep_list else next(iter(common))
    return result


def expand_group_roles(group_id: int, group_roles: dict[int, set[int]],
                       child_groups: dict[int, set[int]]) -> set[int]:
    """Resolve roles in a group and its descendants; tolerate corrupt cycles."""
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
