# Stage 10 — Security and Reliability

This stage owns security, privacy, audit and reliability documentation.

## Authoritative documents

| Subject | Location |
|---|---|
| Security and privacy engineering standard | [`architecture/SECURITY_AND_PRIVACY_ENGINEERING_STANDARD.md`](../architecture/SECURITY_AND_PRIVACY_ENGINEERING_STANDARD.md) |
| Module security standard | [`architecture/MODULE_SECURITY_STANDARD.md`](../architecture/MODULE_SECURITY_STANDARD.md) |
| Module token design | [`architecture/MODULE_TOKEN_DESIGN.md`](../architecture/MODULE_TOKEN_DESIGN.md) |
| Egress policy | [`contracts/modules/v1/egress_policy.md`](../../contracts/modules/v1/egress_policy.md) |
| Module security and compliance research | [`research/cybersecurity/README.md`](../research/cybersecurity/README.md) |
| Security and privacy governance (Part 10) | [`roadmap/part-10/FINAL_SECURITY_AND_PRIVACY_GOVERNANCE.md`](../roadmap/part-10/FINAL_SECURITY_AND_PRIVACY_GOVERNANCE.md) |
| Security, privacy and access governance (Part 8) | [`roadmap/part-08/SECURITY_PRIVACY_AND_ACCESS_GOVERNANCE.md`](../roadmap/part-08/SECURITY_PRIVACY_AND_ACCESS_GOVERNANCE.md) |
| Security and quality gates | [`roadmap/part-05/SECURITY_AND_QUALITY_GATES.md`](../roadmap/part-05/SECURITY_AND_QUALITY_GATES.md) |
| Risk register | [`research/RISK_REGISTER.md`](../research/RISK_REGISTER.md) |
| Failure escalation and rollback | [`roadmap/part-08/FAILURE_ESCALATION_AND_ROLLBACK_GOVERNANCE.md`](../roadmap/part-08/FAILURE_ESCALATION_AND_ROLLBACK_GOVERNANCE.md) |
| E09 module specification | [`modules/skylar-module-security.md`](../08-modules-and-integration/modules/skylar-module-security.md) |

## Implemented controls

- Bearer access token; paired device tokens with per-device limits; master-only token and module-token management.
- Loopback bind by default; remote bind needs an allow-list; TLS settings; security headers; HSTS only when TLS is configured.
- Body-size and rate limits; kill switch; request IDs.
- Approval gate bound to arguments, single use, expiring; command allow-list with no shell; workspace confinement.
- Untrusted-text wrapper; prompt fences; taint rule blocking outbound tools after private and untrusted data combine.
- Secret redaction; audit log; AES-256-GCM encrypted backups with scrypt key derivation; export/delete endpoints.
- Module tokens stored as hashes; plain token only in child environment; runtime token files mode 0600; gateway scope checks when a registry record is enabled and enabled modules require a scope.

## Known limits

- Single-user prototype; no multi-user isolation; not hardened for public internet exposure.
- Database file not encrypted at rest; use disk encryption and separate backups/passphrases.
- Modules are not an OS sandbox.
- Prompt fences reduce injection risk but are not a complete injection classifier.
- central `auth.scopes` is only enforced for enabled registry records; the legacy feature-flag path has no central scope list.
- E09/E10 enforcement and storage stay central; do not move gateway middleware behind an optional module.

## Reliability

- Graceful module-unavailable responses; stream keepalive/cancel; stop preserves partial text.
- Kill switch and run registry; failure handling for tool and module calls.
- Backups with manifest hashes; restore and verify scripts.
- Remaining reliability work: health poller, circuit breaker, scheduler and resource mutex (not built).

## Links

- **Upstream:** [Engineering and Design](../06-engineering-and-design/README.md)
- **Downstream:** [Releases and Current State](../11-releases-and-current-state/README.md)
