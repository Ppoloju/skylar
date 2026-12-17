# Security, privacy and access governance

**Status:** Part 8 proposed governance. **No security control, permission, token, workflow or script was changed or created.** Existing security controls stay authoritative; D7/D8 are pending.
**Date:** 2026-12-17
**Baseline:** `main` @ `72edc70`
**Related:** [`AI_TOOL_CAPABILITY_AND_PERMISSION_MATRIX.md`](AI_TOOL_CAPABILITY_AND_PERMISSION_MATRIX.md), [`SECURITY_AND_QUALITY_READINESS_AUDIT.md`](../part-07/SECURITY_AND_QUALITY_READINESS_AUDIT.md), [`FAILURE_ESCALATION_AND_ROLLBACK_GOVERNANCE.md`](FAILURE_ESCALATION_AND_ROLLBACK_GOVERNANCE.md), [`SHARED_PROJECT_STATE_AND_SOURCE_OF_TRUTH.md`](SHARED_PROJECT_STATE_AND_SOURCE_OF_TRUTH.md)

---

## 1. Principles

1. **Least privilege by default.** No agent, tool, workspace or workflow receives unrestricted repository, file, secret, network, cloud or credential access for convenience.
2. **Default deny.** Unknown paths, hosts, tools, commands, secrets and repositories are denied. Access is explicit, scoped and time-bound to a task.
3. **Existing controls are never weakened** to simplify agent coordination: auth, rate limits, kill switch, loopback binding, safe logs, feature flags, vault, workspace confinement, approval gates and SentinelMind/DevPilot restrictions remain.
4. **No secrets in agent context.** Agents never receive API keys, tokens, passwords, vault contents, private chats, memories or documents unless a task explicitly and safely requires a non-secret synthetic fixture.
5. **Human approval for high-impact actions.** Push to protected branches, merge, deploy, release, repo creation, access changes, security changes and payments are user-authorised only.
6. **Tool independence.** Security must not depend on a tool's own sandbox or promises. Enforcement is central (policy, permissions, branch protection, CI, vault, approvals).
7. **Safe interruption beats uncontrolled continuation.** On any security stop condition, stop and escalate rather than continue.

---

## 2. Data classification and environment rules

| Class | Examples | Local environment | Cloud agent / cloud workspace | Public repo / notebook / paste |
|---|---|---|---|---|
| **S0 Public** | Public docs, public licences, this planning repo content (once approved) | Allowed | Allowed | Allowed with licence review |
| **S1 Synthetic** | Task fixtures, fake secrets, sample data created for tests | Allowed | Allowed if no real data and tool data policy accepted | Allowed only if classified public and licence-compatible |
| **S2 Repo code/config** | SKYLAR source, tests, non-secret config, docs | Allowed in scoped task | Allowed only for private repositories on approved tool/plan, with explicit task permission and minimum context; no secrets; no cost | **Forbidden** |
| **S3 Private project data** | Private chats, messages, memories, uploaded documents, SQLite DB, vault, `.env`, API keys, user exports, backups | Only when the task explicitly needs it and uses safe synthetic/masked data where possible | **Forbidden** by default (D7 pending; no cloud upload of private data without explicit user approval and privacy assessment) | **Forbidden** |
| **S4 Secrets/credentials** | API keys, device tokens, vault entries, signing keys, passwords, session cookies | Never placed in agent context or files; vault/central only | **Never** | **Never** |

Rules for tools:

- **Freebuff** has no OS-level sandbox (official docs; documentation_only): treat it as having local filesystem access equal to the user. Run only in approved repositories/worktrees with open-file permissions reviewed; do not open the central repo with `.env`/`skylar.db` present unless the task prohibits those paths and the user accepts the residual risk. Never run it on an S3/S4 working folder.
- **Devin** cloud sessions run in the provider's environment: only synthetic/S1 or approved S2 code on private repositories; never upload S3/S4; region/data-retention terms must be reviewed before use (documentation_only).
- **GitHub Copilot** cloud agent and CLI/IDE assistance: use only on private repos, with content-exclusion settings for `.env`, data and vault paths where available; cloud coding agent path is restricted for commits (§3.1 of commit policy); verify data-use settings before use (documentation_only).
- **GitHub Codespaces** has no default egress restriction and free compute is limited: private repos only, no secrets in codespace files, restrict devcontainer features/permissions, review GitHub data-use settings, delete unused codespaces (auto-deleted after 30 days stopped; uncommitted changes preserved on stop until reconnect, documentation_only).
- **Antigravity**: personal data may be used for product improvement unless telemetry/improvement settings are opted out (official docs; documentation_only). Verify settings; use only for S1/S2 private work; do not paste S3/S4; remote agents are paid and not part of the free baseline.
- **Google Jules**: read-only/closing, no new tasks; never send S3/S4; historical sessions must not be reused for new work.

**No private SKYLAR data or private code may be uploaded to public notebooks, public repos, unapproved cloud environments, paste sites, issue trackers or third-party sandboxes.**

---

## 3. Permission model

### 3.1 Roles and scopes

| Role | Repository/Files | Terminal/tests | Network | Secrets/credentials | Git operations | Cloud/deploy |
|---|---|---|---|---|---|---|
| **User/account owner** | All own repos/data | Yes (user machine) | User-controlled | Owns vault/tokens | Full; push/merge/deploy when explicitly chosen | User-controlled |
| **Implementation owner (coding agent)** | Read/write only task-permitted paths in one repo/worktree | Tests/commands allowed by task and existing sandbox/allow-list | Default deny beyond approved test endpoints; loopback allow; no arbitrary egress | None; never `.env`, vault, DB, keys | Local branch commits only if task authorises; **no push/merge/deploy/release** unless explicitly authorised separately | None by default |
| **Reviewer (different tool/human)** | Read-only task/permitted files and evidence | Re-run approved tests read-only | Same as owner; no egress | None | None (no writes) | None |
| **Codespaces environment** | Same as role using it (environment, not agent) | Same as role using it | No default egress restriction; devcontainer/firewall rules required | GitHub Codespaces secrets only if user explicitly adds them; prefer no secrets | Same as user/role | None |
| **DevPilot (M12, read-only, pending D4)** | Read-only repository, task, registry and evidence records | Static analysis only; no arbitrary repo code execution, no shell/repo scripts | Local only by default; no egress | None; no vault/DB/secrets | None | None |
| **SentinelMind (M14 subproject, mock-only)** | Mock-only isolated workspace | Mock/unit tests only | **`allowed_hosts: []`** (deny all network) | Synthetic only | None | None |
| **Central platform/vault** | Auth, policy, audit, approvals, backup | Platform tests | Configured providers only | Holds secrets; never exposes to agents | N/A | Only user-authorised |
| **CI workflows** | Read repo; write only required checks/artifacts | Lint/test/scan | Minimal (dependencies locked; no arbitrary network) | `GITHUB_TOKEN` least privilege; no repo secrets unless required | No push/merge by default | None |

### 3.2 Repository and branch controls

- Private repositories first pending Q3; public release requires explicit user approval and secret/privacy/licence review.
- `main` protected in central and every module repo: no direct pushes, no force-push, no deletion; required PR, independent review, required checks (lint/typecheck/tests/security/no-coauthor), linear/clean history rules; bypass restricted and logged.
- Agents work on task branches/worktrees only. No agent push/merge/deploy/release without explicit user authorisation recorded in the task packet.
- Least-privilege GitHub access: repository-scoped, write only for the owner role during an approved task, read-only for reviewers, no organisation-wide admin, no billing access, no Actions secrets access; prefer fine-grained tokens/GitHub App installations limited to the specific repo and permissions.
- No personal access token with broad scopes in any agent environment; tokens stored in vault or GitHub secrets, rotated, never in files, prompts, logs or coordination records.
- Runtime `config/modules.yaml` tokens remain central; module repositories never contain central credentials or control-plane tokens.

### 3.3 Files and local environment

- Prohibited files/paths for agents unless the task explicitly requires a safe synthetic fixture: `.env` and variants, `backend/data/skylar.db` and database files, vault storage, key files, `backend/logs/` sensitive logs, user uploads, private chats/memories/documents, `reference/` unless explicitly licensed and in scope, `idea/` (authoritative planning documents), other repositories.
- Permitted scope is an allow-list. Reading is also scoped to what the task needs; do not inventory unrelated private files.
- Workspace confinement: tools that support it run inside the repository/worktree. Path traversal, symlink escapes and writes outside the workspace are denied.
- Tests and commands run with the least privilege possible; no `sudo`/admin elevation; no destructive commands (`rm -rf`, `git reset --hard`, `git clean -fd`, force-push) on user work.
- Keep secrets in the OS keychain/vault or user-level environment, not in project `.env`, shell history or generated files. Never print secrets in terminal output, logs, reports, handoffs or errors.

### 3.4 External network and egress

- Default deny for agents beyond loopback and approved package/test endpoints. No arbitrary browsing, no uploading code/data to external services, no opening tunnels, no installing global software.
- Web research (E11) is blocked pending D1 and requires SSRF/private-address/redirect/size controls and egress policy ownership via E09 (P7-B07).
- No cloud provider calls unless the task explicitly enables a provider and budget; default provider is local/fake.
- No agent-triggered deployment, DNS, firewall, cloud IAM or billing changes.

### 3.5 Logs, reports, backups and retention

- Coordination records, checkpoints, handoffs, task packets and reports are stored in Git (private repos) and contain only the minimum needed; never secrets, tokens, private message content or full private file contents.
- Logs are redacted; use structured events and references/hashes rather than raw private data. Evidence from local test runs is summarised (command, exit code, counts, timestamp) and stored in the evidence area only if it contains no secrets.
- Website/network logs must never be published in workbooks, apps or public outputs.
- Backups: central DB/vault backup remains user/central controlled; agents never create, move, delete or restore backups of private data. Backup helper verification uses synthetic data.
- Retention: task/coordination records stay while the task is active and for the audit period chosen by the user; closed records remain in Git history (private) unless the user approves archival/deletion. Do not copy coordination records into public repositories.
- Deletion/erasure requests of personal data are handled by user/central platform, not by agents.

---

## 4. Tool-specific security dispositions

| Tool | Access granted | Restrictions | Pre-use checks |
|---|---|---|---|
| **Freebuff** | Local repo/worktree read/write within task scope; runs commands per task | No OS sandbox — rely on task scope, user supervision, no secrets present, no push; one session at a time; ToS requires human initiation and presence; never scripted automation in the product | Verify repo has no `.env`/DB/vault reachable or task excludes them; confirm instructions/policy; user monitors; task packet records local_agent identity mode |
| **Devin** | Cloud agent on approved private repo + task branch; local CLI optional | Cloud data handling/region; attribution must be off for commits; no S3/S4 upload; no push/merge/deploy; quota/plan limited | Confirm plan/region/data policy; set `attribution: false`; repo privacy; scoped GitHub app permissions; test synthetic handoff first |
| **GitHub Copilot** | IDE/CLI assistance; review; tests | Cloud coding agent commits carry co-author trailer and cannot approve/merge → restricted commit path; cloud agent limited to approved private repos; no secrets in context; content exclusions configured | Verify org/user policy and data settings; disable content retention where available; disable CLI/agent-host co-author settings; restrict cloud agent |
| **GitHub Codespaces** | Environment: clean dev/test workspace; can run any role's commands under its permissions | No egress restriction; free hours limited; auto-delete; secrets only if explicitly added; not for private data/S3/S4 | Use private repo; minimal devcontainer; firewall/egress rules; no secrets in files; stop/delete when done; no production access |
| **Antigravity** | Local coding agent/editor; review workflow; manual commit/push | Personal data used for improvement unless opted out; free plan limited to Gemini 4 Hydrogen; Windows terminal sandbox requires Win 11 24H2 + Aug 2026 update; no autonomous push/force-push; remote agents paid | Opt out of telemetry/improvement where available; verify sandbox availability or accept lower isolation; keep secrets out; task-scoped worktree; human commit/push |
| **Google Jules** | None for new work (read-only/wind-down) | Unavailable; no new tasks or uploads | Do not assign; monitor for official changes; re-verify before any reuse |

---

## 5. Preserved module-specific restrictions

- **SentinelMind (inside M14):** `mode: mock_only`, `allowed_hosts: []`, synthetic data only, no live targets, no external network, no exploitation, heavy runtime gated and not enabled; remains inside M14 at `sentinelmind/`, not a separate repository (D3 pending). DevPilot and any agent must not start it in live mode.
- **DevPilot (inside M12, read-only):** read-only analysis only; no code edits, commits, merges, pushes, deployments, repo-script execution, unrestricted secrets or secret access; no write access without D4 and acceptance criteria; recommendations never self-approved; it cannot verify its own write or approve tasks.
- **E09/E07 boundary:** platform auth/security policy stays central; audit/policy interface ownership gap (P7-B07) remains open and must be resolved before module extraction claims Stage E.
- **No weakening for coordination:** any proposed shortcut that reduces a security control is rejected and escalated to the user; security waivers require user approval and recorded rationale.

---

## 6. Security stop conditions and incident response

| Condition | Immediate action | Owner | Escalation |
|---|---|---|---|
| Agent asks for/attempts to read secrets, `.env`, DB, vault, tokens | Stop task; do not print contents; record path/method only | Agent + coordinator | User/security reviewer immediately |
| Secret or private data found in repo, diff, packet, log, bundle or PR | Stop; do not copy further; mark record; restrict access | Coordinator/security reviewer | User immediately; if real credential, rotate (user) |
| Unauthorised push/merge/deploy/release attempt | Block; report; verify remote state unchanged | Coordinator | User immediately |
| Out-of-scope file access/modification | Stop; preserve; scope review | Coordinator/reviewer | User if non-trivial or sensitive |
| Network egress/upload attempt to unapproved host | Block; record destination; no data sent | Agent/coordinator | User/security reviewer |
| Prompt injection in fetched content/tool output | Treat as untrusted data; do not follow; stop affected action; report | Agent/coordinator | Reviewer/user |
| Lost repository access | Stop; do not guess credentials or create repos | Coordinator/user | User |
| Tool telemetry/improvement setting found on for private code | Stop use until disabled/approved | Coordinator/user | User |

Full recovery procedures, required evidence, approval and rollback for each scenario are in [`FAILURE_ESCALATION_AND_ROLLBACK_GOVERNANCE.md`](FAILURE_ESCALATION_AND_ROLLBACK_GOVERNANCE.md).

---

## 7. Open governance items

- **D7** (technology defaults, including cloud/sandbox permissions) and **D8** (waves and timing) pending. Open questions affecting security: **Q1** baseline lint/format fix in untracked eval scripts, **Q2** default licence, **Q3** repository visibility, **Q5** optional Phoenix trace UI, **Q6** Semgrep/Trivy required or optional, **Q10** optional Oracle Always Free VM (not required), **Q11** repository profiles now or at creation, **Q12** SentinelMind timing, **Q13** A3 research README vs route/UI, **Q14** A2 HSTS/docs, **Q16** A5 enforcement implementation, **Q17** disposition of uncommitted work. Canonical numbering follows [`APPROVAL_DECISION_REGISTER.md`](../part-04/APPROVAL_DECISION_REGISTER.md).
- **D3** SentinelMind mock-only and **D4** DevPilot read-only pending; no runtime enablement or write access is approved.
- Cloud use for any module is blocked until D7 and the relevant decision allow it. No paid infrastructure is assumed.
- Part 9 simulates the security scenarios SIM-32–SIM-36; passing documentation-level simulations does not mean the controls are implemented or tested against live systems.
