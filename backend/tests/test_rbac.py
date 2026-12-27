from app.rbac import expand_group_roles, intersect_scopes


def test_scope_intersection_is_restrictive() -> None:
    assert intersect_scopes([{"station": ["SVO", "DME"]}, {"station": ["SVO"]}]) == {"station": ["SVO"]}


def test_conflicting_scopes_have_no_intersection() -> None:
    assert intersect_scopes([{"station": "SVO"}, {"station": "DME"}]) is None


def test_missing_scope_attribute_is_unrestricted() -> None:
    assert intersect_scopes([{}, {"company": "A"}]) == {"company": "A"}


def test_nested_group_expansion_and_cycle_protection() -> None:
    roles = expand_group_roles(
        1,
        {1: {10}, 2: {20}, 3: {30}},
        {1: {2}, 2: {3}, 3: {1}},
    )
    assert roles == {10, 20, 30}
