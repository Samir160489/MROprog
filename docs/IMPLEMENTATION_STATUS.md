# Implementation Status

This file records the current engineering baseline. It is not a certification or production-readiness statement.

## Implemented in the initial foundation

- FastAPI application and health endpoint.
- SQLAlchemy models for accounts, roles, permissions, role assignments and audit events.
- Configurable permission bundles, role groups, group-role links and user-group memberships.
- Alembic initial schema and follow-up migration for bundles/groups.
- Password hashing using Argon2 through pwdlib.
- Short-lived signed access tokens using JWT.
- Bearer authentication dependency and current-user endpoint.
- Login audit events.
- Restrictive scope-intersection helper and nested role-group expansion helper with cycle protection.
- CI workflow and initial unit tests.

## Not yet implemented or not yet verified

- Full administrator CRUD API and installed-client IAM administration screens.
- SSO/MFA, refresh-token rotation, revocation, session/device management and rate limiting.
- Full permission resolution across direct roles, group memberships, nested groups and bundles.
- End-to-end scope evaluation and enforcement on every business API operation.
- Approval workflow and segregation-of-duties enforcement.
- Tamper-evident audit storage and retention controls.
- Fleet/MRO business modules and desktop/mobile clients.
- Production secrets management, hardened deployment, backup/restore and security review.
- Successful CI run and integration test verification.

## Bootstrap

Set a strong random JWT_SECRET_KEY of at least 32 characters in the environment. Apply migrations with alembic upgrade head. Create the first technical security administrator interactively with python -m app.bootstrap_admin from the backend directory.

The bootstrap role grants only the IAM management permission. It does not grant maintenance approval, certifying-staff or release-to-service authority.
