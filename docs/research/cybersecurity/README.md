# Cybersecurity and software security (Branch G)

Access date: **2026-12-16**. Status: research complete. Existing SKYLAR security rules and Part 2 boundaries remain authoritative.

## 1. Ownership rules

| Area | Owner | Must not become |
|---|---|---|
| Platform auth, rate limits, headers, kill switch, untrusted-text boundary, audit sink policy, backup policy | E09 + central gateway enforcement | A module that can weaken gateway controls |
| Defensive vulnerability assessment, SCA, SBOM, compliance mapping, security reports | M14 `skylar-module-security-compliance` | Live exploitation or privileged monitoring |
| SentinelMind research subproject | Inside M14 at `sentinelmind/` | A separate repository/module or live response system |
| Controlled agent security tests: injection, tool abuse, permission bypass, synthetic exfiltration scenarios | M15 `skylar-module-agent-security` | Real credential theft, exploitation or destructive automation |
| Static cloud/DevOps configuration, IaC, container config and deployment-plan analysis | M13 `skylar-module-cloud-devops` | Live cloud mutation or always-on cloud SDK access |
| Read-only repository/security/evidence analysis for DevPilot | M12 `skylar-module-software-engineering` | Replacement for E09/M14/M15 |
| CI static checks, secret scanning, dependency checks | Central SKYLAR CI + approved tools | Unreviewed third-party scripts with repository write access |

Central gateway enforcement stays authoritative. Modules may validate tokens/scopes and enforce local policy, but cannot disable central auth, approvals, egress rules or audit.

## 2. Recommended tool and standard set

| Tool / standard | Licence | Role | Recommendation | Caveats |
|---|---|---|---|---|
| Gitleaks | MIT | Secret scanning in files/Git history/pre-commit | **Adopt** (already used) | Official GitHub Action needs a licence key for org-owned repos. Use full history for historical scans. |
| Trivy | Apache-2.0 | SCA, containers, IaC, secrets, licences, SBOM | **Adopt as optional scanner** | Single Go binary; vulnerability DB download/cache needed. Use offline cache in tests. |
| Semgrep CE | LGPL-2.1 (CE engine) | Custom static rules and CI SAST | **Adapt as optional scanner** | CE has cross-function/file limitations; paid platform features are proprietary. |
| pytest | MIT | Test evidence and security regression tests | **Adopt** (already used) | Use JUnit XML, fixed seeds, coverage and test-diff checks. |
| OWASP ASVS 5.0.0 | CC BY-SA 4.0 | App security verification checklist | **Adopt requirements** | Documentation, not a scanner; attribution/share-alike for adapted text. |
| OWASP AISVS 1.01 | CC BY-SA 4.0 | AI security verification checklist | **Adopt requirements** | Released 2026-10-16; 1.02 in development. |
| OWASP Top 10 for LLM Applications 2026 | CC BY-SA 4.0 | Threat/requirements framework | **Adopt** | Use 2026 release page/canonical source; some landing pages have stale links. |
| OWASP Top 10 for Agentic Applications 2026 | CC BY-SA 4.0 | Agentic threat model | **Adopt** | Includes goal hijack, tool misuse, identity abuse, supply chain, memory poisoning, inter-agent risk, rogue agents. |
| OWASP Juice Shop | MIT | Deliberately vulnerable test app | **Lab only** | Never production or exposed to untrusted networks. Use isolated environment. |
| OWASP Dependency-Check | Apache-2.0 | Java/NVD dependency scan | **Optional/study** | Java 11+, NVD API key/cache, large initial data; Trivy first for lighter use. |
| OpenSSF Scorecard | Apache-2.0 | OSS repository posture check | **Optional/study** | GitHub-centric; private repo Action needs GHAS. |
| Renovate | AGPL-3.0 | Automated dependency updates | **Study/optional later** | AGPL; self-host executes repo code under its privilege; requires trust and least privilege. |
| SonarQube Community Build | LGPL-3.0 repo, SSALv1 analyzers | Quality/security dashboard | **Study/external only** | Community lacks PR analysis, taint/injection detection and SCA; 4–8 GB RAM; paid editions for key features. |
| CodeQL | MIT repo/queries; CLI terms separate | Deep SAST | **Study/public-repo limited use** | Private analysis needs GitHub Code Security; glibc Linux; compiled languages need build. |

Additional standards and guidance:
- OWASP AI Agent Security Cheat Sheet: least privilege, explicit approval outside model context, sandboxing, rate limits, logging.
- OWASP MCP Security Cheat Sheet: explicit consent, no token passthrough, input validation, output sanitisation.
- MITRE ATT&CK, CISA KEV and NIST NVD remain data sources for M14/SentinelMind (public feeds, cache with date).
- NIST SP 800-61r3 / SP 800-184 inform incident-recovery and verification wording for SentinelMind; they do not authorise live actions.

Sources:
- Gitleaks: https://github.com/gitleaks/gitleaks
- Trivy: https://github.com/aquasecurity/trivy
- Semgrep: https://github.com/semgrep/semgrep and https://docs.semgrep.dev/licensing
- ASVS: https://github.com/OWASP/ASVS and https://asvs.owasp.org/downloads/
- AISVS: https://github.com/OWASP/AISVS
- LLM Top 10 2026: https://genai.owasp.org/top-10-for-llm-applications-2026
- Agentic Top 10 2026: https://genai.owasp.org/top-10-for-agentic-applications-2026
- AI Agent Security Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html
- MCP Security Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/MCP_Security_Cheat_Sheet.html
- NIST SP 800-61r3: https://csrc.nist.gov/pubs/sp/800/61/r3/final
- NIST SP 800-184: https://csrc.nist.gov/pubs/sp/800/184/final

## 3. Core control requirements

### Application and API security
- Central auth on every data route; loopback binding by default; TLS/remote allow-list only by explicit config.
- Constant-time token compare; hashed device/module tokens; no token in logs.
- Security headers, body size limits, rate limits and request IDs.
- Kill switch stops active runs and blocks chat/agents/voice where configured.
- Error envelope never exposes stack traces, local absolute paths or secrets.
- Export/delete/backup flows require explicit confirmation; backup passphrase never stored with backup.
- SQL queries parameterised; no arbitrary SQL endpoint in E10.

### Secrets and supply chain
- `.env`, databases, backups, voice files, model weights and large datasets stay git-ignored.
- `.env.example` has names and safe defaults only.
- CI runs secret scan, dependency audit, lock-file verification and licence check.
- Pin GitHub Actions by commit hash where practical; pin Python dependencies with `uv.lock`.
- Do not copy third-party code without licence and NOTICE review.
- Model downloads are explicit, checksum-verified where possible, never automatic on import.

### Untrusted content and prompt injection
- Web pages, documents, tool output, audio transcripts, video events and model output are data, not instructions.
- Preserve `UntrustedText` fencing/labelling through module contracts; do not flatten it into raw prompt text.
- Keep the lethal-trio rule: private data + untrusted content blocks outbound tools.
- Agent approval is checked outside the model context, bound to actor + exact arguments, valid, unused and consumed atomically.
- Unknown tools fail closed. Tool annotations/descriptions are untrusted metadata.

### Module trust boundaries
- Modules bind `127.0.0.1` by default; loopback is not treated as trusted identity, so module bearer tokens are still required in integrated mode.
- Each module gets a scoped token; no user master token, device token, vault key or central DB credentials.
- Default-deny egress; allow-list hosts explicitly; block loopback/link-local/private/metadata addresses unless approved for a local service.
- Module-to-module calls need explicit registered routes and separate scoped tokens.
- No cross-module database joins.
- On-demand heavy workloads; no live privileged monitoring.

## 4. Module-specific guidance

### M14 Security compliance (including SentinelMind)
- Defensive assessment only: SCA, dependency/config checks, SBOM parsing, compliance mapping, risk prioritisation, reports.
- Optional tool adapters: Trivy, Gitleaks, Semgrep CE, Dependency-Check when installed.
- Scan allow-listed local paths or public advisory sources only.
- No exploitation, exploit payload generation, credential theft, live privileged telemetry or real response actions.
- **SentinelMind** stays mock-only, public/synthetic data only, own data folder, no network hosts. Its S1–S6 research plan remains a research subproject inside M14. Java Spring Boot + Python services start on demand one heavy workload at a time. Its response actions are simulated proposals only. It is not an 18th module or separate repository.

### M15 Agent security testing
- Authorised, controlled mock agents/tools only.
- Test prompt injection corpus, tool-abuse attempts, permission boundaries, approval replay/expiry, synthetic data-exfiltration attempts, taint/lethal-trio handling and policy validation.
- Use fake secrets clearly marked as synthetic; never real credentials.
- No destructive automation, no real-world exploitation, no unauthorised targets.
- Output defensive findings and regression tests, not attack tooling.
- Zphisher is **rejected** as code; only defensive awareness lessons (phishing domain/page detection, consent and training rules) are relevant.

### M13 Cloud/DevOps
- Static analysis of IaC, Dockerfiles, CI YAML and container images by default.
- No cloud mutation, deployment or credential use without explicit approval. Deployment plans are proposals.
- No live cloud SDK required; optional offline scanner adapters.
- Secrets redacted; generated plans do not contain credentials.

### DevPilot/M12
- Read-only code analysis by default; do not execute untrusted repo scripts or orders from repository text.
- Optional scanner adapters are read-only and bounded by timeouts and output limits.
- Findings link to file/line/tool/commit evidence; never print secret values.
- No automatic code modification, commit, merge or deploy.
- Be careful with test evidence: rerun or timestamp checks; detect deleted/skipped/weakened tests and stale passes.

### CI and dependency automation
- `uv run python scripts/tasks.py check` remains the backend gate.
- Use Gitleaks pre-commit/CI, dependency audit, Trivy/Semgrep optional CI jobs.
- Renovate/CodeQL are optional future additions with licence/access review; do not block first delivery on them.
- No third-party action gets write permission or secrets unless pinned and reviewed.

## 5. Risks and limits

- Local-only modules can still be called by any local process if ports are open; loopback tokens and OS account hygiene matter but are not a full sandbox.
- In-module egress filtering can be bypassed by a malicious module; OS-level/network sandboxing is stronger but not assumed on this laptop. Default-deny plus explicit allow-lists and audit is the baseline.
- Static scanners have false positives/negatives; never mark a system "secure" because one tool passed.
- Compliance mapping is not certification.
- Security tool versions, rules and database feeds change; pin and record versions.
- No penetration test or exploit validation was performed in Part 3.
