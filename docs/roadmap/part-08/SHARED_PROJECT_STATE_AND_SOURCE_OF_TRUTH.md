# Shared project state and source of truth

**Status:** Part 8 proposed state design and authority mapping. **No coordination file, schema, database or script was created.** Pending decisions are not approved.
**Date:** 2026-12-17
**Baseline:** `main` @ `72edc70`
**Authority policy:** [`SOURCE_OF_TRUTH_AND_DOCUMENT_AUTHORITY.md`](../part-06/SOURCE_OF_TRUTH_AND_DOCUMENT_AUTHORITY.md)
**Only implementation ledger:** [`idea/part-06-implementation-plan.md`](../../01-idea-and-vision/idea/part-06-implementation-plan.md)

---

## 1. Problem the state must solve

The six tools do not share memory, chat history, tasks, branches, permissions or live progress. A tool can be unavailable at any time (quota, outage, session end, Jules shutdown). The user must be able to switch tools and continue the **same** task without recreating it or losing context.

Therefore, the shared state must be:

- independent of any agent, provider or local workspace;
- version-controlled and readable by a human;
- machine-readable and schema-validated;
- portable between Windows, Git worktrees and cloud development environments;
- offline/₹0 with no mandatory server or database;
- complementary to `idea/` and the official ledger, never a competing source of truth;
- free of secrets, private payloads and real user data.

---

## 2. Source-of-truth hierarchy

The existing hierarchy in [`SOURCE_OF_TRUTH_AND_DOCUMENT_AUTHORITY.md`](../part-06/SOURCE_OF_TRUTH_AND_DOCUMENT_AUTHORITY.md) is extended, not replaced. **`idea/` outranks all derived documents.** A coordination record never overrides a canonical source.

| Subject | Authoritative source | Coordination-state role | Conflict rule |
|---|---|---|---|
| Project scope and requirements | `idea/` (all ten parts; `idea/README.md`) | Task packets reference exact sections; never redefine scope | `idea/` wins. Stop if a task packet appears to contradict it. |
| Implementation status / ledger | `idea/part-06-implementation-plan.md` §16 | Coordination records task state only; they do not tick or replace ledger boxes | A coordination `COMPLETED` state does not mean a ledger milestone or implementation status changed. Only the authorised ledger process updates the ledger. |
| Module boundaries and ownership | `docs/architecture/EXISTING_MODULE_CATALOG.md`, `SPECIALISED_MODULE_CATALOG.md`, `MODULE_DEPENDENCY_MATRIX.md`, `MODULE_DATA_OWNERSHIP.md`; profiles in `docs/roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md` | Task packet `module_id` and permitted files reference canonical module IDs; repository registry records identity/metadata | Canonical catalog/roadmap detail wins over summary reports. Title drift is escalated, not silently resolved. |
| Technical decisions / ADRs | `idea/part-10-appendices-g-m.md` (ADR-001–026) and pending decisions in the approval register | Task packet references ADR/D IDs; no local ADR copies or redefinitions | ADR-019–026 status conflict with pending D items is unresolved: stop and escalate (see §3 and [`PART_08_DECISION_AND_REQUIREMENT_TRACEABILITY.md`](PART_08_DECISION_AND_REQUIREMENT_TRACEABILITY.md)). |
| Pending decisions and approvals | `docs/roadmap/part-04/APPROVAL_DECISION_REGISTER.md` (D1–D10, Q1–Q17) | Task packets and gates reference canonical IDs. Proposed Q18–Q20 stay separate and unapproved | Only explicit user approval recorded in the canonical register changes status. A recommendation or task-packet text is not approval. |
| Task ownership and active work | Coordination state (`state/active-work.json`, task history, handoff records) after adoption | Canonical for who may write a task/file/branch; single active owner | If two records disagree or a lock is stale, stop; do not overwrite. |
| Repository identity and naming | Proposed [`REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md`](REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md) (D10 pending); canonical naming standard `docs/research/REPOSITORY_STRUCTURE_AND_NAMING_STANDARD.md`; runtime config `config/modules.yaml` later | Registry holds ID→repo/description/status; no duplicate runtime config | Names are proposals pending D10. No silent rename of an existing repo. Runtime registry only pins approved modules. |
| API contract | `docs/architecture/MODULE_API_STANDARD.md` and `API_AND_CONTRACT_ENGINEERING_STANDARD.md`; after Wave 0 freeze, `contracts/modules/v1/` schemas | Task packet names target contract version; evidence records contract kit results | Contract v1 is a draft; do not implement a private contract variant. Stop on conflict. |
| Security and privacy requirements | `idea/part-04`, `idea/part-09` Appendix F, `docs/architecture/MODULE_SECURITY_STANDARD.md`, `SECURITY_AND_PRIVACY_ENGINEERING_STANDARD.md`, [`SECURITY_PRIVACY_AND_ACCESS_GOVERNANCE.md`](SECURITY_PRIVACY_AND_ACCESS_GOVERNANCE.md) | Task packet carries security/privacy restrictions and data class | Security rules are never weakened for convenience. SentinelMind stays mock-only and DevPilot read-only. |
| Verification evidence | Evidence records and logs under coordination state, classified with the five levels | Evidence manifest links command, exit code, timestamp, commit, file/line; `agent_reported` ≠ `verified` | No claim upgrades without executed evidence. Conflicts are escalated; ledger update rules still apply. |
| Research and benchmarks | `docs/research/` and `idea/benchmarks/` (raw data immutable) | Task packets link evidence; no copies of raw data | Research is point-in-time and not an approval. |
| Engineering standards / lifecycle | `docs/architecture/*STANDARD*.md`, `docs/roadmap/part-05/` | Task lifecycle and evidence use these standards; Part 8 adds orchestration-specific rules | Later Part 8 rules refine coordination without overwriting canonical standards. |

---

## 3. Conflict-resolution procedure

1. **Stop.** An agent that finds two authoritative sources disagreeing must stop work on the affected item instead of choosing the interpretation it prefers.
2. **Record.** It creates a conflict/escalation note with the exact paths/lines, both statements, affected task ID, impact and timestamp. The note goes into the task record or an escalation log; it does not modify either source.
3. **Do not implement a pending decision.** If one source implies a decision that the register still lists as pending, the pending status governs; the task is blocked.
4. **Escalate to the user/coordinator.** The user resolves the conflict by recording a decision or authorising a correction through the proper document/PR process. Agents do not edit `idea/`, the ledger, ADRs or the decision register.
5. **Resume only after resolution is recorded.**
6. **Known conflicts that must be treated as unresolved in Part 8–10:**
   - ADR-019–026 decision wording vs pending D1–D10 (P7-B04).
   - Part 6 Q-index mismatch at `docs/roadmap/part-06/DECISION_AND_OPEN_QUESTION_RECONCILIATION.md:30` (canonical Part 4 register governs; P7-B09).
   - Part 7 module-title drift vs canonical catalogs/blueprint (P8-F03).
   - `README.md` research claim vs runtime (P7-B05) and HSTS doc claim vs `headers.py` (P7-B06) — roadmap/security corrections, not silent fixes.
   - Untracked `docs/` and uncommitted user work vs shared visibility (P7-B10 / P8-F02).
   - `tasks.py check` failing at Ruff (P7-B03).

---

## 4. Machine-readable coordination state

### 4.1 Proposed location and layout (not created in Part 8)

```text
docs/coordination/                         # proposed; version-controlled in central `skylar`
├── README.md                              # how to read and update the state
├── registry/
│   ├── modules.yaml                       # canonical repository/module registry (from Part 8 registry)
│   ├── tools.yaml                         # tool roles, permission caps, date-stamped quotas
│   └── active-work.yaml                   # or state/active-work.json; one canonical lock table
├── schemas/
│   ├── task-packet.schema.json
│   ├── handoff.schema.json
│   ├── checkpoint.schema.json
│   ├── active-work.schema.json
│   └── completion-report.schema.json
├── tasks/
│   └── <task_id>.json                     # packet + state history (append-only events)
├── handoffs/
│   └── <task_id>-<nn>.json                # one handoff packet per transfer
├── checkpoints/
│   └── <task_id>-<nn>.json                # checkpoints referenced by handoffs/reports
├── state/
│   └── active-work.json                   # current lock/owner table (single canonical JSON)
└── evidence/
    └── <task_id>/
        ├── manifest.json                  # commands, exit codes, timestamps, levels, hashes
        └── <redacted logs/reports>        # no secrets; bounded size
```

- **Alternative if the user prefers fewer paths:** keep registries in `docs/coordination/registry/` and all task/handoff/checkpoint JSON under `docs/coordination/records/`. The logical model is what matters; Part 9 may confirm the exact layout.
- **No local database** is proposed. A DB is not justified for a solo developer's task count; it is not diffable, not visible to other machines and adds backup/security work. Reconsider only if volume or concurrency evidence requires it.
- **No new repository** is created for coordination state. It lives in the central `skylar` repository because central is the integration authority. A separate coordination repo would split authority and needs explicit user approval.
- **No duplicate runtime registry:** `docs/coordination/registry/modules.yaml` is the governance registry for identity/ownership/approval status. The future runtime `config/modules.yaml` (MODULE_REGISTRY_ARCHITECTURE) holds operational settings (URLs, pins, tokens) for approved modules only. Consistency is checked by CI; one is never treated as the other.

### 4.2 Formats and rules

| Record | Format | Why |
|---|---|---|
| Task packet and state history | JSON (strict schema `"1"`) | Deterministic parsing, validation, tool independence; includes human-readable title/objective/summary fields. |
| Handoff and checkpoint | JSON + Markdown summary | Machine-readable fields for the receiver; summary for a human reviewer/PR comment. |
| Evidence manifest | JSON | Commands, exit codes, counts, timestamps, commit/branch, file paths/hashes, evidence level, redaction flag. Logs are separate redacted text files. |
| Repository and tool registries | YAML | Human-readable editable structured data with comments; strict required keys. |
| Active-work lock | JSON | Single source of truth for ownership/locks; updated atomically with history events. |
| Human explanation / index | Markdown | Human navigation and summary; never the only copy of machine fields. |

**Common rules:**

1. UTF-8; LF or platform-normalised text; ISO-8601 UTC timestamps (`YYYY-MM-DDTHH:MM:SSZ`).
2. A `schema_version` field on every record; validators must reject unknown required-field omissions and wrong types.
3. IDs: task IDs follow `TP-<WAVE_OR_TRACK>-<MODULE|CENTRAL>-<NN>` (for example `TP-W1A-E03-01`, `TP-W0-CENTRAL-01`, `TP-RA-CENTRAL-01`). Handoffs/checkpoints use `<task_id>-H<NN>` / `<task_id>-C<NN>`.
4. Every record names `project: SKYLAR`, `module_id`, `repository` and `base_commit` (or an explicit `none — repository not created` where applicable).
5. **No secrets or private payloads.** Never store `.env` content, tokens, private chats, memories, documents, real user data or database rows. Redact logs; skip secret-like files; record that redaction happened.
6. Bounded size: evidence logs should be trimmed to relevant output with exact commands and summaries; large raw artifacts stay outside Git with a hash and location record (never in a public place).
7. Append-only history for state transitions; corrections are new events with reason, not silent edits. Current owner/lock is always derivable from the latest event.
8. Evidence files are immutable once recorded; a correction creates a new evidence entry.

### 4.3 Example task record (illustrative only — not a real or authorised task)

```json
{
  "schema_version": "1",
  "task_id": "TP-EXAMPLE-E03-01",
  "title": "Illustrative task packet example",
  "project": "SKYLAR",
  "module_id": "E03",
  "wave_or_stage": "WAVE_1A",
  "repository": "skylar-module-llm",
  "base_commit": "0000000000000000000000000000000000000000",
  "branch": "feat/tp-example-e03-01-illustration",
  "assigned_agent": "Freebuff",
  "implementation_owner": "user:example / Freebuff-session-example",
  "reviewer": "human:user",
  "authorisation": {"recorded": false, "reference": "none — example only"},
  "status": "DRAFT",
  "permitted_files": ["docs/example.md"],
  "prohibited_actions": ["push", "merge", "deploy", "edit ledger", "access secrets"],
  "dependencies": ["D5 pending", "Wave 0 not complete"],
  "test_requirements": ["exact commands recorded here"],
  "evidence_requirements": ["command, exit code, timestamp, evidence level"],
  "created_at": "2026-12-17T00:00:00Z",
  "history": [{"event": "created", "at": "2026-12-17T00:00:00Z", "note": "illustrative example"}]
}
```

This example must not be used as an authorisation. Real records follow the full schema in [`TASK_PACKET_AND_LIFECYCLE_SPECIFICATION.md`](TASK_PACKET_AND_LIFECYCLE_SPECIFICATION.md).

---

## 5. Who writes which state

| Record | Writer | Rule |
|---|---|---|
| Task packet (creation, scope, owner, approvals) | User/coordinator only | Owner may not widen scope or change approvals. |
| Task state history / checkpoint | Current implementation owner (append), user/coordinator for handoff transitions | Writing only in `IN_PROGRESS`; transitions follow the lifecycle; history is append-only. |
| Active-work lock | User/coordinator (or current owner during an approved handoff record) | Single writer; lock lists `(repo, branch/worktree, file_globs) -> task_id + owner`. No overlapping lock. |
| Handoff packet | Outgoing owner creates; coordinator confirms; receiver records verification | No writes by receiver until ownership transfer is recorded. |
| Completion report / evidence | Implementation owner records; reviewer verifies/appends review result | Owner cannot upgrade its own evidence to `verified`; reviewer/human does. |
| Repository registry | User/coordinator or central owner (documentation PR) | Changes follow repo creation/naming approval; no silent renames. |
| Tool/quota registry | User/coordinator after date-stamped verification | Agents may propose an update with a source link; they do not claim quota. |
| Decision register / ledger / ADRs | User/authorised record owner only | Never agent-updated. |
| Escalation/incident records | Any agent may propose; user/coordinator records | Append-only; preserves evidence; no secrets. |

---

## 6. Git visibility and the untracked-`docs/` issue

Current verified state (2026-12-17): branch `main` @ `72edc70`; `docs/` is untracked; pre-existing modified/untracked files remain in the working tree. Q17 and proposed Q18 are open. **Part 8 did not commit, stage or move them.**

Consequences for the shared state:

1. Coordination files under `docs/coordination/` are **not visible** to another tool, another machine or a cloud agent until they are committed (and pushed to a shared branch or `main` with user approval). Local untracked files are not shared state.
2. Cross-environment handoff (for example Freebuff local → Devin cloud → Codespaces) is **blocked** until at least the task packet, active-work record, last checkpoint, handoff packet and evidence manifest are committed to a branch visible to the receiver, or transferred as a user-approved bundle.
3. **User-mediated fallback until Q17/Q18 is decided:** the user exports the complete bundle (task JSON, handoff JSON, checkpoint, evidence manifest, patch/bundle of changes) with hashes and passes it directly to the receiving tool; the receiver records the bundle source and verifies hashes. This is a controlled manual handoff, not an automated pipeline.
4. **Required before Part 9 live-tool simulation and before any implementation:** the user decides how `docs/` and coordination state are committed (Q17/Q18) and how the uncommitted baseline is handled. Part 9 may simulate the bundle path without committing anything.
5. The coordination state must never be committed to a public repository or uploaded to a public notebook/cloud environment. Repository visibility is pending Q3 (private first recommended).

---

## 7. Retention, backup and hygiene

- Coordination records are kept with the project history; do not delete records that support completed tasks, a release or an audit. Superseded records remain as historical entries.
- Backups follow the central backup policy when adopted; no separate backup database is introduced.
- Evidence carries redacted logs only; raw sensitive artifacts are never stored in the state. If a secret is found, follow [`FAILURE_ESCALATION_AND_ROLLBACK_GOVERNANCE.md`](FAILURE_ESCALATION_AND_ROLLBACK_GOVERNANCE.md) scenario F-10/F-11.
- Periodic hygiene (proposed, manual until automation is authorised): check active-work locks for stale owners, verify open tasks reference existing handoffs, validate schemas, check no secrets in evidence, confirm coordination state and repository registry match, and confirm ledger untouched.

---

## 8. Completion rule

Shared state is sufficient for a task only when:

- the task packet is complete and schema-valid;
- exactly one implementation owner is recorded and no overlapping lock exists;
- approvals and dependency gates are recorded as satisfied (or the task is `BLOCKED`);
- checkpoints and evidence are recorded with timestamps after the last edit;
- handoff verification is recorded before a new owner writes;
- the official ledger is unchanged unless the authorised process updated it with evidence.
