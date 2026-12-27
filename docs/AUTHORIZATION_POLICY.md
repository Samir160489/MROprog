# MROprog Authorization Policy

## Decision model

MROprog uses server-side, deny-by-default authorization. Every business operation
must call the centralized policy service; client-side visibility is not an
authorization boundary.

A permission is identified by its stable permission code (for example,
`fleet.aircraft.read`). The caller supplies trusted server-derived resource
context such as airline, department, station, aircraft, task, document and
information classification. Never trust a client to assert attributes that
the server can resolve itself.

## Grant sources

1. Direct user-to-role assignments.
2. Roles attached to the user's active role-group membership. Membership in a
   parent group includes roles attached to that group and its descendants.
3. Permission bundles attached to an active role.

Direct assignments and group memberships have independent validity windows,
active flags and scopes. Disabled users, roles, groups and bundles do not grant
access. Expired and not-yet-valid assignments/memberships do not grant access.

## Scope composition

Scopes are flat JSON objects. A scalar means exact equality; an array means an
allow-list. An omitted attribute is unrestricted. Effective scope is the
intersection of the source assignment/membership scope and the permission
scope. An empty intersection grants nothing. Missing required context denies
the scoped grant. Malformed scope data fails closed.

This engine deliberately does not union scopes from different assignments.
Each assignment path is evaluated independently, preventing an accidental
scope expansion caused by merging role grants.

## Effects and decision

- `allow` grants a permission when its effective scope matches the request.
- `deny` blocks the permission when its effective scope matches the request.
- A matching explicit deny overrides every matching allow, regardless of
  whether the allow came from a direct role, nested group or bundle.
- Bundles are additive allow sources; explicit deny remains attached to
  role-permission rules and always takes precedence.
- No matching allow means deny.

The policy result includes the reason and matching grant provenance to support
access diagnostics and audit records.

## Separation of duties

IAM administration roles are not maintenance approval roles. System or
Security Administrator permissions must not implicitly grant engineering
approval, certifying-staff privileges or release-to-service. Qualifications,
aircraft-type authorizations and certifying privileges remain separate domain
records and must be checked by the relevant maintenance workflow in addition
to IAM authorization.

## Operational integration requirement

The policy engine is a shared backend service, not a complete security boundary
until every protected API/service operation invokes it. IAM management endpoints
are intentionally not introduced in this change; they follow after policy
tests and migration validation.
