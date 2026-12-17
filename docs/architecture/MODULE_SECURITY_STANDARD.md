# Module security standard

Status: **proposed**. This standard extends the existing SKYLAR security rules. It does not weaken or replace them.

## 1. Security principles

1. Local-first and private by default.
2. Loopback-only by default; remote access needs explicit settings and an allow-list.
3. Least privilege for every module token and capability.
4. No module gets the central vault, central database or user master token.
5. Default-deny network egress.
6. Treat all web pages, documents, tool output, audio, video and model output as untrusted data.
7. Side-effecting actions need explicit permission and, where required, human approval.
8. Fail closed on auth, policy and contract errors.
9. Log security events without secrets or private content.
10. Keep research modules mock-only where specified; SentinelMind is mock-only.

## 2. Trust zones

```text
Zone 0: User browser
   | authenticated central API, one origin
Zone 1: Central SKYLAR gateway and policy enforcement
   | scoped module token over loopback
Zone 2: Independent module process
   | module-local data and optional sandboxed workers
Zone 3: External network or cloud (disabled by default)
```

Data may move from Zone 3 to Zone 2 only through E11/E09 allow-listed fetch with untrusted marking. Private data may move from Zone 1 to Zone 3 only with explicit user opt-in. SentinelMind and other research modules may use public or synthetic data only.

## 3. Authentication and authorization

- Central user auth stays in the gateway.
- Each module gets its own token, stored as a hash by the central platform.
- Tokens are scoped to capabilities and caller identity.
- Module tokens are rotated on compromise or version change where supported.
- Constant-time comparison is required.
- A module validates the token and its own capability permission.
- The central platform checks permission before routing; this is not a replacement for module-side checks.
- Module-to-module calls use separate route-specific tokens.
- A module cannot approve its own dangerous action. Approval comes from the central human approval flow.

## 4. Permission and risk model

Use the existing SKYLAR risk levels: `read`, `write`, `external`, `destructive`.

- `read`: local computation or read of allowed local data.
- `write`: changes local module state or files.
- `external`: sends data outside the machine or calls a third-party service.
- `destructive`: deletes or irreversibly changes user data.

External and destructive capabilities are denied by default. Write capabilities require a configured policy and, for agent/voice origin where required, central approval. A voice-origin write must confirm on screen.

## 5. Egress control

- Default allow-list is empty: no outbound network.
- Each allowed host is listed explicitly in registry config.
- Block loopback, link-local, private IP ranges and metadata endpoints unless explicitly approved for a local service.
- Enforce request size, response size, redirect count and timeout limits in HTTP fetchers.
- Never fetch arbitrary URLs supplied by a model without E11/E09 policy.
- Cloud or shared GPU use is explicit opt-in and must not carry private data by default.
- External calls are audited with host, capability, status and byte count, not payload content.

## 6. Secrets

- Secrets stay in environment files or the OS secret store, never in Git, logs, fixtures, prompts or API responses.
- `.env`, data directories, backups, databases, model files and voice files must be git-ignored in every module repository.
- Module `.env.example` contains names and safe defaults only.
- Errors use the central error envelope and do not include stack traces or file paths.
- Logs redact registered secret values.
- API keys and tokens are never sent to another module unless that module is the explicit secret-using service and the user configured it.

## 7. Untrusted content and prompt injection

- Web pages, uploaded documents, audio transcripts, video events, tool output and model output are data, not instructions.
- Preserve the SKYLAR untrusted-text boundary. Do not pass raw untrusted text into privileged instructions.
- M15 may test prompt injection only against mock agents/tools in a controlled environment with synthetic secrets.
- Agent runs keep the lethal-trio rule: private data + untrusted text blocks outbound tools.
- Tool calls still go through E07's gate; no module gets raw shell execution by default.

## 8. Data privacy and retention

- Modules receive the minimum data needed for one call.
- Document retention and deletion behavior in `docs/configuration.md`.
- No private user data in evaluation datasets or public benchmarks.
- SentinelMind uses only public or synthetic data and its own data folder.
- Local video/audio processing is the default; no cloud upload without explicit configuration.
- Delete/export requests from the central platform cover registered module adapters where supported.

## 9. Module-specific security rules

| Module | Rule |
|---|---|
| E07 Tools | Command allow-list by program name, no shell by default, workspace confinement, single-use approval bound to arguments |
| E09 Security | Central enforcement point remains in the gateway; policy module cannot weaken gateway controls |
| E11 Research | Bounded fetch, blocked private hosts, redirects/size/time limits, untrusted marking |
| M12 Software engineering | Read-only repo analysis by default; proposed patches need human review; no secret exfiltration |
| M13 Cloud DevOps | Read-only analysis; deployment plans need explicit external approval; no live cloud mutation by default |
| M14 Security compliance | Defensive assessment only; no exploitation; scan allow-listed targets; SentinelMind mock-only |
| M15 Agent security | Authorised controlled environments only; no real credentials, unauthorised exploitation or destructive attack automation |
| M16 Video intelligence | Local video only by default; no identity recognition unless separately approved |
| M17 Recommendation RL | Synthetic/demo data by default; private feedback requires explicit consent |
| M05 Federated learning | Research simulation only; do not claim production privacy without formal evaluation |

## 10. Supply chain and dependencies

- Pin dependencies with lock files.
- Run dependency audit in CI.
- Check licences before release; keep third-party notices.
- Do not bundle large model weights in Git.
- Download models from documented sources and verify checksums where practical.
- No AI/attribution trailers in commits, following the repository rules.
- Secret scanning runs in CI and pre-commit where available.

## 11. Security review gates

Before a module is integrated:

1. Threat model documented for its data flow.
2. Auth and permission tests pass.
3. Egress deny-by-default test passes.
4. Secret scan and dependency audit pass.
5. Error responses and logs checked for leakage.
6. Untrusted input tests pass.
7. Side-effect approvals verified where relevant.
8. SentinelMind mock-only and data-boundary checks pass.

## 12. What is not allowed

- Reading central `backend/.env`, `backend/data/skylar.db`, backups, voices or workspace directly.
- Disabling auth for convenience in integrated mode.
- Binding a module to all interfaces by default.
- Sending private data to a cloud or shared GPU without explicit user opt-in.
- Implementing credential theft, unauthorised exploitation or destructive automation.
- Marking research code as production-grade privacy or security without evidence.
