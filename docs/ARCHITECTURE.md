# Architecture

## Target topology
Installable Windows, Linux and Android clients communicate with centralized backend services over a corporate LAN or explicitly approved VPN/ZTNA channel with MFA. Clients must not connect directly to PostgreSQL, object storage or internal administration ports.

## Backend
The initial backend is a modular monolith implemented with Python, FastAPI and SQLAlchemy. PostgreSQL is the primary transactional database. Alembic will manage schema migrations. Long-running tasks and search infrastructure may be added when justified.

## Client applications
Flutter/Dart is the proposed shared client stack for Windows, Linux and Android. A working prototype must validate platform support, offline behavior, secure local storage, file handling, accessibility and update distribution before the technology is finalized.

## Document storage
Documents are stored in S3-compatible object storage and accessed only through authorized backend services. Maintain immutable revision history, checksums, metadata, applicability and access audit.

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
Support references to AMM, IPC, CMM, FIM, SRM, WDM, SWPM, MPD, MRB, SB and AD, including effectivity, revisions, part/serial numbers and aircraft configuration. OEM material may be stored only where the organization has the required rights.

MSN is the stable airframe identity. Registration marks are time-bounded attributes with their own history, not the primary aircraft key.

## Network boundaries
- API gateway/reverse proxy is the only public-facing application entry point where public exposure is explicitly approved.
- Database, object storage and administrative services remain in private network segments.
- Production, test and development environments are separated.
- Privileged access uses managed secure channels and MFA.
- Deny-by-default network rules are required.

Begin with a modular monolith. Extract services only where independent scaling, ownership, resilience or deployment cadence creates measurable value.
