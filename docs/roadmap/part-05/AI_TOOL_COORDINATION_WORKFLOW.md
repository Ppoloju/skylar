# AI development-tool coordination workflow

**Status:** Proposed governance for the fixed six-tool development set. No tool is added or replaced without an explicit decision.
**Fixed tool set:** Freebuff, Devin, GitHub Copilot, GitHub Codespaces, Antigravity, Google Jules.
**Source documents:** [`docs/roadmap/part-04/AI_DEVELOPMENT_TOOL_ALLOCATION.md`](../part-04/AI_DEVELOPMENT_TOOL_ALLOCATION.md) (high-level allocation), [`docs/roadmap/part-04/DEVPILOT_ENGINEERING_INTELLIGENCE_ROADMAP.md`](../part-04/DEVPILOT_ENGINEERING_INTELLIGENCE_ROADMAP.md), [`docs/research/devpilot/DEVPILOT_REQUIREMENTS.md`](../../research/devpilot/DEVPILOT_REQUIREMENTS.md), [`docs/research/devpilot/DEVPILOT_MODULE_DECISION.md`](../../research/devpilot/DEVPILOT_MODULE_DECISION.md), [`setup/environment.md`](../../../setup/environment.md).
**Date:** 2026-12-16

---

## 1. Fundamental rule: the tools do not share state

The six tools **cannot see each other's chat, working tree, memory, tasks or approvals automatically**. Coordination happens only through repository artefacts: task packets, branches, PRs, issues, registry/config files, reports and the implementation ledger. Every handoff is explicit and evidence-based.

**GitHub Codespaces is a development environment, not an autonomous coding agent** — it provides clean Linux environments for verification; it does not generate or own work.

## 2. Tool roles and limitations

| Tool | Type | Appropriate role | Hard limitations |
|---|---|---|---|
| **Freebuff** | Coding assistant | Scoped implementation tasks, docs drafting, refactors within a task packet | No shared state; output must be verified; quota limits unknown — treat as best-effort |
| **Devin** | Autonomous coding agent | Self-contained multi-step tasks with clear acceptance criteria; can run commands/tests | Same isolation rule; must not touch files outside its packet scope; claims need evidence |
| **GitHub Copilot** | IDE assistant | Inline completions, test generation, small fixes while a human/agent drives | No autonomous task ownership; context is local to the editor session |
| **GitHub Codespaces** | Cloud dev environment | Clean-clone installs, Linux/Java verification, contract-kit runs, Stage C evidence | Not an agent; environment only; free-tier hours are limited and not guaranteed |
| **Antigravity** | Agentic IDE/agent | Repository-scale implementation tasks, Wave 0 foundation work | Same isolation rule; work must be committed to a branch to be visible to others |
| **Google Jules** | Async coding agent | Well-specified async tasks producing PRs | Async latency; PRs need independent review; no shared state |

Exact per-wave allocation follows `AI_DEVELOPMENT_TOOL_ALLOCATION.md`; this document governs *how* they coordinate, not *which* does what in each wave.

## 3. Common coordination artefacts

Every delegated task uses a **task packet** (issue, doc section, or message record) containing:

| Field | Content |
|---|---|
| Task ID | Unique ID (e.g. `W1A-E03-01`) tied to module + wave |
| Module | E01–E11 / M01–M17 / central `skylar` |
| Owner | Exactly one implementation owner (tool + session/person) |
| Allowed file scope | Paths the owner may create/modify |
| Dependency status | Which tasks/decisions must be complete first |
| Active-work ownership | Confirms no other agent owns overlapping files |
| Branch | Branch name the owner works on |
| Acceptance criteria | Checkboxes mapped to test/lifecycle stages |
| Test instructions | Exact commands to run |
| Evidence requirements | Commands + exit codes + evidence labels required |
| Completion report | Where/how the owner reports (PR description, report file) |

**Rule: one implementation owner per task at a time.** Other agents may review, comment or verify — they must not independently modify the same task or files without explicit reassignment recorded in the packet.

## 4. Coordination workflow

```text
coordinator (human or designated agent)
   │  issues task packet (ID, scope, owner, acceptance, evidence)
   ▼
owner tool executes on its branch ──► commits + pushes (or produces diff)
   │
   ▼
independent verifier (different tool/human) runs acceptance checks
   │
   ▼
PR opened with evidence ──► review ──► merge or reassign
```

Handoff procedure:

1. Owner completes work on its branch; nothing is "done" until pushed/visible in the shared repo.
2. Completion report lists: files changed, commands run, exit codes, evidence labels, known gaps.
3. Verifier re-runs acceptance commands independently; `agent_reported` → `verified` only after independent check.
4. If verification fails, the task returns to the owner or is reassigned explicitly — never silently picked up by a second agent mid-flight.

## 5. Pre-work checklist for every agent

Before starting any task, the agent must:

1. Read `CONTRIBUTING.md`, the task packet, and relevant `idea/` + `docs/` sections.
2. Check whether the capability already exists (search code + docs) or another module owns it (`MODULE_DEPENDENCY_MATRIX.md`).
3. Confirm the task's approvals are recorded (D/Q status) — do not implement pending-decision workarounds.
4. Confirm no other active task packet owns the same files.
5. Verify the working tree state; never overwrite uncommitted user work.

## 6. DevPilot governance (inside M12 — pending D4)

DevPilot is the proposed **read-only engineering intelligence** subsystem of M12 `skylar-module-software-engineering`. It supports all six tools by producing verified evidence about repository state.

**Capabilities (from Part 3/4 research):** repository analysis, architecture analysis, dependency analysis, test/quality analysis, static security analysis, agent-report verification, progress tracking, evidence collection, cross-module dependency analysis, integration readiness, regression identification, next-task recommendations.

**Five evidence levels (mandatory vocabulary):**

| Level | Meaning |
|---|---|
| `verified` | Independently confirmed by executed check |
| `partially_verified` | Some evidence confirmed, gaps remain |
| `documentation_only` | Supported by docs only, not executed |
| `agent_reported` | Claimed by an agent/tool, not yet verified |
| `unverified` | No evidence |

**Hard guardrails:**

- Read-only: no source edits, commits, pushes, merges, deploys.
- No arbitrary repository script execution; no access to private secrets by default.
- No deployment mutation; analysis only.
- DevPilot output is evidence for humans/agents — it never approves its own or others' work.
- Mock-only until M14-style isolation gates are met where applicable.

## 7. Resource and budget rules for tool use

- Codespaces/free tiers: bounded usage; verify current free quotas before relying on them — quotas are not guaranteed or permanent.
- One heavy workload at a time on the local baseline; heavy verification jobs go to Codespaces/Kaggle in bounded windows.
- ₹0/month: no tool workflow may introduce a paid mandatory dependency.
- Sequential execution on the 2-core laptop; parallel work happens in separate repos/branches, merged deliberately.

## 8. What agents must never do

- Assume another tool saw their context, branch or report.
- Modify files outside the task packet's allowed scope.
- Mark work complete without the packet's evidence requirements.
- Create module repositories, implement pending-decision modules, or tick the `idea/` ledger.
- Treat Codespaces (or any environment) as an autonomous agent.
