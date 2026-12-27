# Architecture

## Target topology
Installable Windows, Linux and Android clients communicate with centralized backend services over a corporate LAN or explicitly approved VPN/ZTNA channel with MFA. Clients must not connect directly to PostgreSQL, object storage or internal administration ports.

## Backend
The initial backend is a modular monolith implemented with Python, FastAPI and SQLAlchemy. PostgreSQL is the primary transactional database. Alembic manages schema migrations. Long-running tasks and search infrastructure may be added when justified.

## Client applications
Flutter/Dart is the proposed shared client stack for Windows, Linux and Android. A working prototype must validate platform support, offline behavior, secure local storage, file handling, accessibility and update distribution before the technology is finalized.

## Multi-tenant organisation model
MROprog targets airlines and maintenance organisations of different sizes, countries and organisational structures.

- Each customer organisation is represented by a tenant with its own locale, time zone and lifecycle status.
- A user can hold memberships in more than one tenant. Membership is separate from authentication identity.
- Organisation units form a tenant-owned hierarchy. Unit types are configurable values, not a fixed airline chart.
- Stations and bases belong to a tenant and can be associated with an organisation unit.
- Aircraft type catalogues, fleet identifiers and aircraft records are tenant-scoped. MSN is the stable airframe identity; registration is a separately maintained attribute and must gain effective-dated history before operational use.
- Aircraft configurations are revisioned and effective-dated.
- Compliance profiles are tenant-owned and identify jurisdiction, authority, framework and version. A profile is configuration metadata, not proof of regulatory approval.
- Integration connections are tenant-owned. Credentials are represented only by secret-manager references; secret values must not be stored in ordinary configuration JSON.

## Tenant isolation requirements
Tenant ownership in the initial schema is a foundation, not a completed security boundary. Before customer or operational data is loaded, tenant context must be derived from authenticated server-side membership and enforced in every repository query, service operation, background job, export, search and file access. Cross-tenant foreign-key relationships must be rejected. PostgreSQL row-level security should be evaluated as defence in depth. Client-supplied tenant identifiers must never be trusted as authorization evidence.

Existing IAM tables are not yet tenant-scoped. Tenant-aware roles, assignments, permission evaluation and audit partitioning are a required next implementation stage. Do not treat the current schema as safe for multi-tenant production use.

## Document storage
Documents are stored in S3-compatible object storage and accessed only through authorized backend services. Maintain immutable revision history, checksums, metadata, applicability and access audit. OEM material may be stored only where the organisation has the required rights.

## Domain modules
- Fleet and Aircraft
- Engineering
- Maintenance Planning
- Production
- Technical Library
- Defect Management
- Component and Material Management
- Personnel and Competence
- Quality and Compliance
- Reliability
- Reporting
- IAM and Security
- Integration

## Technical library
Support references to AMM, IPC, CMM, FIM, SRM, WDM, SWPM, MPD, MRB, SB and AD, including effectivity, revisions, part/serial numbers and aircraft configuration.

## Localization and workflows
Store canonical codes independently of translated labels. Localize client strings, controlled vocabularies, dates, times, number formats and units. Documentation metadata must support language, revision and applicability. Workflow definitions must be tenant-configurable and versioned; workflow changes must not rewrite historical decisions.

## Network boundaries
- API gateway/reverse proxy is the only public-facing application entry point where public exposure is explicitly approved.
- Database, object storage and administrative services remain in private network segments.
- Production, test and development environments are separated.
- Privileged access uses managed secure channels and MFA.
- Deny-by-default network rules are required.

Begin with a modular monolith. Extract services only where independent scaling, ownership, resilience or deployment cadence creates measurable value.
