# Security Requirements

## Information classification
- Public: approved public information.
- Internal: internal organizational information.
- Confidential: defect records, maintenance records, personal, commercial and operational data.
- Restricted / Controlled: OEM documentation and technical, contractual, export-controlled or regulatory material subject to additional restrictions.

## Technical controls
- TLS 1.2 or higher; TLS 1.3 preferred.
- Encryption at rest for databases, documents and backups.
- Centralized key management using KMS/HSM or equivalent.
- Secrets managed outside source code, logs and container images.
- Private network segments for databases and object storage.
- VPN/ZTNA and MFA for remote and privileged access.
- SSO through OIDC or SAML 2.0 where supported.
- Append-only or tamper-evident audit logs, monitoring and alerting.
- Controlled download/export, with DLP and document watermarking where required.
- Malware scanning, file validation, checksums and immutable document revision history.
- Data minimization, retention rules and secure deletion.
- Encrypted isolated backups, defined RPO/RTO, restore testing and disaster recovery planning.
- Segregated production, test and development environments.
- SAST, DAST, dependency and container scanning, penetration testing and remediation.

Do not upload OEM manuals or restricted material unless the organization has the necessary storage and distribution rights. Validate data localization, privacy, licensing, contractual and aviation regulatory requirements before deployment.

The alpha must not be publicly exposed and must not contain real personal, commercial, operational or OEM-restricted information. These are target controls, not a claim that they are already implemented.
