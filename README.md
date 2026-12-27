# MROprog

**MROprog is an independent open MRO platform for aviation maintenance processes.**

MROprog is designed as a modular, client-server platform for aviation maintenance workflows, technical records, fleet configuration, personnel competencies, materials, quality and compliance.

## Product principles

- Installable desktop applications for Windows and Linux, plus an Android application.
- No end-user browser interface. Developer-only API documentation may be enabled in development environments.
- Centralized application services; clients connect through an approved corporate LAN or protected remote-access channel.
- PostgreSQL as the primary relational database.
- Modular monolith at the start; service extraction only when justified.
- Configurable RBAC/ABAC, deny-by-default authorization and auditable access.
- Protection of technical, operational, personal, commercial and controlled information.

## Initial technology direction

- Backend: Python, FastAPI and SQLAlchemy.
- Database: PostgreSQL.
- Client applications: Flutter/Dart as the proposed shared client technology for Windows, Linux and Android; validate with a working prototype.
- Deployment: Docker.
- Document storage: S3-compatible object storage behind backend services.
- Search: OpenSearch when justified by scale and requirements.

## Planned domain modules

Fleet/Aircraft, Engineering, Maintenance Planning, Production, Technical Library, Defect Management, Component/Material Management, Personnel/Competence, Quality/Compliance, Reliability, Reporting, IAM/Security and Integration.

## Repository layout

- `backend/` — backend service and tests.
- `docs/` — product, architecture and security documentation.
- `.github/` — contribution templates and CI.

## Project status

This is an early development baseline. It is not approved for operational maintenance decisions, airworthiness determinations or aircraft release-to-service activities.

## License

AGPL-3.0. See [LICENSE](LICENSE).
