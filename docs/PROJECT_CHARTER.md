# Project Charter

## Purpose
MROprog is an independent open MRO platform for aviation maintenance processes.

## Product scope
A multi-user client-server platform for aviation maintenance organizations, with installable Windows, Linux and Android clients connected to centralized application services. Planned domains include fleet and aircraft data, engineering, maintenance planning, production, technical publications, defect management, materials and components, personnel competencies, quality, reliability, reporting, identity and access management, and integrations.

## Product boundary
There is no end-user browser application or web portal. Browser-based API documentation may be enabled only in development or controlled engineering environments.

## Principles
1. Safety- and compliance-aware design.
2. Traceable records and configuration history.
3. Least privilege and separation of duties.
4. Secure-by-default deployment.
5. Modular architecture and incremental delivery.
6. Open development with controlled handling of restricted information.

## Initial delivery
Establish the repository baseline, architecture, development environment, backend foundation, access-control domain model and automated tests.

## Non-goals of the initial alpha
The alpha is not an approved operational MRO system. It must not be used as the authoritative source for airworthiness, maintenance release or aircraft dispatch decisions. Do not populate it with real personal, commercial, operational or OEM-restricted data during early development.

All fleet counts, effort estimates, costs and delivery dates remain planning assumptions until validated.
