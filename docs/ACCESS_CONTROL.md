# Access Control: RBAC and ABAC

## Principles
- Default deny and least privilege.
- Explicit deny overrides allow.
- Every server-side operation is authorized: read, create, update, delete, search, export, report and download.
- UI visibility is not a security boundary.
- Separation of duties applies to controlled approvals.
- Temporary privilege elevation expires automatically and is audited.

## Configurable administration
Roles and permissions are administrator-configurable through the installed client application. Role titles such as Technician, Engineer or Shift Supervisor are templates only, not hard-coded authorization logic.

Administrators can create, edit, copy, deactivate and archive roles; assign permissions by module, resource, action and scope; create permission bundles; and organize roles into categorized and nested groups. Group nesting must prevent cycles.

A user may hold multiple roles simultaneously. Roles may be assigned directly or through user/organizational groups. Assignments record scope, validity period, assigning actor, reason and approval reference. Bulk assignment, review and permission-matrix export are required.

## RBAC and ABAC
RBAC grants permissions through roles. ABAC applies contextual constraints such as operator/company, department, station/base, aircraft, task, document, information classification and competency/authorization.

Scope combination must not accidentally broaden access. Evaluate explicit denies, grants, assignment validity, contextual attributes and mandatory policy constraints. Missing context must not result in wider access.

## Competence and maintenance authority
Qualification, aircraft-type authorization, certifying-staff privileges and release-to-service authority are separate records. They must not be inferred from job title or role name and must be checked at the point of the relevant operation.

System Administrator and Security Administrator are technical security roles, separate from the MRO operational hierarchy. They do not automatically receive maintenance approval or certification privileges.

## Explainability and audit
Provide an effective-permissions view explaining why a user can or cannot perform an action. Changes to roles, permissions, groups and assignments must be audited with actor, timestamp, before/after state and justification.

## Initial implementation status
This document defines target behavior. A partial authorization foundation is not proof that all API routes, clients or workflows are protected. Integration, migrations, administration UI, full group expansion, scope intersection and security review remain required.
