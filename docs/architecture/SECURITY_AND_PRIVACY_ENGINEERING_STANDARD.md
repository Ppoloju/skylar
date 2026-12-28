# Security and privacy engineering standard

**Status:** Proposed engineering standard. Normative implementation rules that extend — and never weaken — [`MODULE_SECURITY_STANDARD.md`](MODULE_SECURITY_STANDARD.md) and the `idea/` security model (Appendix F, ADRs).
**Source documents:** [`MODULE_SECURITY_STANDARD.md`](MODULE_SECURITY_STANDARD.md) (security principles, trust zones, review gates), [`idea/part-09-appendices-a-f.md`](../01-idea-and-vision/idea/part-09-appendices-a-f.md) Appendix F (threat model, privacy rules, security checklist), [`idea/part-10-appendices-g-m.md`](../01-idea-and-vision/idea/part-10-appendices-g-m.md) (ADR-013/014 Piper licence boundary, ADR-026 scoped tokens), [`docs/roadmap/part-04/SECURITY_AND_QUALITY_GATES.md`](../roadmap/part-04/SECURITY_AND_QUALITY_GATES.md) (21 controls, ASVS/AISVS/OWASP baseline), [`docs/research/cybersecurity/README.md`](../research/cybersecurity/README.md).
**Date:** 2026-12-16

---

## 1. Relationship to existing security model

This document translates the approved module security architecture into engineering requirements. It does not replace:

- The central gateway's enforcement point (auth, headers, kill switch, permission gate, audit sink) — these stay in `skylar`.
- The existing SKYLAR runtime rules: deny-by-default tools, single-use 5-minute approvals bound to argument digests, `UntrustedText` fence rendering, scoped memory, workspace confinement, command allow-list, Stop contract (Appendix D/F).
- SentinelMind's mock-only isolation and `allowed_hosts: []`.
- DevPilot's read-only role inside M12 (D4 resolved 18 December 2026; implemented in `modules/skylar-module-software-engineering/`).

Moving enforcement into independently deployed modules without a reviewed ADR is prohibited.

## 2. Authentication and authorization engineering

| Control | Requirement |
|---|---|
| Module tokens | Per-module scoped bearer tokens, stored hashed centrally, injected only into adapter env (D6 resolved 18 December 2026; hashed central store and rotation/revocation implemented; gateway checks `auth.scopes` for enabled registry records; modules without a record stay on the legacy feature-flag path) |
| Comparison | Constant-time token comparison |
| Scope check | Module validates token scope AND capability permission on every request |
| Module-to-module | Separate scoped tokens per route; never the user's master token |
| Approval | Modules cannot approve their own dangerous actions; approval comes from the central human flow |
| Fail closed | Auth, policy and contract errors deny; no fail-open paths |
| Testing | Missing/wrong/expired/insufficient-scope token tests mandatory in `tests/security/` |

## 3. Network and egress engineering

- Default allow-list is **empty**: no outbound network.
- Every permitted host is explicit registry/config entry; block loopback, link-local, private ranges and metadata endpoints unless an approved local service requires them.
- HTTP fetchers enforce request size, response size, redirect count and timeout limits.
- Arbitrary model-supplied URLs are never fetched without E11/E09 policy.
- Non-loopback binding requires TLS and explicit opt-in; default bind is `127.0.0.1`.
- SentinelMind keeps `allowed_hosts: []` — no egress at all.
- Cloud/shared GPU use is explicit opt-in and never carries private data by default.

## 4. Secrets management

- Secrets only in environment files or OS secret store; never in Git, logs, fixtures, prompts, docs examples or API responses.
- `.env`, `data/`, `workspace/`, `voices/`, backups, `*.db`, model files git-ignored everywhere.
- `.env.example` contains names and safe defaults only.
- Registered secret values are redacted from logs.
- API keys/tokens are never forwarded to another module unless that module is the explicit secret-using service and the user configured it.
- gitleaks runs in pre-commit and CI (`backend/scripts/gitleaks.sh`, `.pre-commit-config.yaml`); module repos adopt the same check.

## 5. Untrusted input and prompt-injection engineering

- Web pages, uploaded documents, transcripts, video events, tool output and model output are data, not instructions.
- Preserve the `UntrustedText` boundary: untrusted text is never concatenated into privileged instruction channels.
- Modules that consume untrusted content mark outputs with provenance fields (contract v1.0.0 frozen 19 December 2026; M12 and E03 use the provenance/findings fields).
- M15 agent-security tests run only against mock agents/tools in controlled environments with synthetic secrets — never real credentials or unauthorised targets.
- Lethal-trio rule preserved: private data + untrusted text blocks outbound tools (E07 gate remains authoritative).

## 6. Data privacy and ownership engineering

- Modules receive the minimum data needed per call; no module reads central `backend/data/skylar.db`, `backend/.env`, backups or voices directly.
- Per-class ownership follows `MODULE_DATA_OWNERSHIP.md`; cross-module database joins are forbidden.
- No private user data in evaluation datasets, benchmarks or public fixtures.
- SentinelMind uses public/synthetic data and its own data folder only.
- Local audio/video processing is default; no cloud upload without explicit configuration.
- Delete/export requests propagate through registered module adapters where supported.

## 7. Module-specific security rules (normative)

| Module(s) | Binding rule |
|---|---|
| E07 Tools | Command allow-list by program name, no shell by default, workspace confinement, single-use approval bound to arguments |
| E09 Security | Gateway enforcement stays in `skylar`; extracted helpers cannot weaken gateway controls |
| E10 Data | Central vault stays in `skylar`; modules get storage ports/adapters only |
| E11 Research | Bounded fetch, blocked private hosts, redirect/size/time limits, untrusted marking |
| M12 Software engineering / DevPilot | Read-only repo analysis; no edit/commit/push/deploy/arbitrary script execution/secret access by default; proposed patches need human review |
| M13 Cloud DevOps | Read-only analysis; deployment plans need explicit external approval; no live cloud mutation by default |
| M14 Security compliance | Defensive assessment only; no exploitation; scan allow-listed targets; SentinelMind mock-only, `allowed_hosts: []` |
| M15 Agent security | Authorised controlled environments only; no real credentials, unauthorised exploitation or destructive automation |
| M16 Video intelligence | Local video only by default; no identity recognition unless separately approved |
| M17 Recommendation RL | Synthetic/demo data by default; private feedback requires explicit consent |
| M05 Federated learning | Research simulation only; no production privacy claims without formal evaluation |

## 8. Supply chain and dependency security

- Pin dependencies with committed lock files; `uv sync --frozen` / equivalent must reproduce.
- Dependency audit in CI (audit adapter per stack; Trivy/Semgrep CE are optional adapters per Q6 — Gitleaks is mandatory).
- Licence check before release; third-party notices preserved (Piper GPL-3.0 boundary per ADR-013/014).
- No model weights, large datasets or voice files in Git; documented download + checksum verification where practical.
- Model downloads are explicit steps, never automatic on import.
- No AI/attribution trailers in commits (`CONTRIBUTING.md`).

## 9. Audit logging engineering

- Every security-relevant event (auth success/failure, permission denial, egress call, approval request/decision, task cancel, secret-access attempt) emits an audit event.
- Audit fields: timestamp, actor/module, request_id, task_id, capability, risk level, decision, result — never secrets or private payloads.
- Modules keep a local bounded log; integrated mode forwards to the central audit sink.
- Audit log is append-only; no module may write to or truncate another module's log.

## 10. Failure isolation engineering

- Module crash/timeout/429 must surface as clean 503/504 through the gateway without taking down `skylar`.
- Circuit breaker and retry policy live in the central adapter (`MODULE_REGISTRY_ARCHITECTURE.md`); modules declare limits, the platform enforces them.
- A module must not stop, restart or reconfigure other modules.
- Feature flags allow per-module disable without code change; rollback = repin previous version.

## 11. Security review gates (pre-integration, normative)

Before Stage D → Stage E integration, all must pass with evidence:

1. Threat model documented for the module's data flow.
2. Auth and permission tests pass (missing/wrong/expired/insufficient scope).
3. Egress deny-by-default test passes.
4. Secret scan + dependency audit pass.
5. Error responses and logs checked for leakage.
6. Untrusted-input / injection tests pass.
7. Side-effect approvals verified where relevant.
8. SentinelMind mock-only and data-boundary checks (where applicable).
9. DevPilot read-only guardrails verified (where applicable).

## 12. Prohibited actions

- Reading central `.env`, `skylar.db`, backups, voices or workspace directly.
- Disabling auth for convenience in integrated mode.
- Binding to all interfaces by default.
- Sending private data to cloud/shared GPU without explicit user opt-in.
- Credential theft, unauthorised exploitation, destructive automation.
- Marking research code as production-grade security/privacy without evidence.
- Weakening central gateway controls from inside a module.
