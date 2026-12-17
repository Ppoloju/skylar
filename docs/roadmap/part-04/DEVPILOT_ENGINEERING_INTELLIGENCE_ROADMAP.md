# DevPilot Engineering Intelligence Roadmap

**Status:** Proposed subsystem roadmap inside `M12` (`skylar-module-software-engineering`), pending user approval of **D4 (Option B)**.  
**Baseline Reference:** [`docs/research/devpilot/DEVPILOT_REQUIREMENTS.md`](../../research/devpilot/DEVPILOT_REQUIREMENTS.md), [`DEVPILOT_ARCHITECTURE.md`](../../research/devpilot/DEVPILOT_ARCHITECTURE.md), [`DEVPILOT_MODULE_DECISION.md`](../../research/devpilot/DEVPILOT_MODULE_DECISION.md).

---

## 1. Strategic Placement in the SKYLAR Roadmap

- **Ownership:** DevPilot is the named engineering-intelligence subsystem inside **`M12 skylar-module-software-engineering`** (Part 3 Option B, recommended for D4 approval). It is **not** a 29th module repository.
- **Why Wave 1A Priority:** Because SKYLAR will be built incrementally using **six heterogeneous AI tools** across **up to 29 repositories** by a solo developer, **agent overclaiming** (`R19`: reporting stale passes, hiding skipped/deleted tests, or asserting features are wired when they are library-only like Phase 8) is one of the highest delivery risks. Building **DevPilot MVP in Wave 1A** turns DevPilot into SKYLAR's automated evidence auditor for Waves 1B–4.

---

## 2. Five-Level Evidence Model (Mandatory Enforcement)

DevPilot enforces strict epistemic hygiene across every scan, claim, and agent session report:

| Evidence Level | Rule | Required Proof |
|---|---|---|
| `verified` | Check executed by DevPilot (or verified CI artifact) **on the current commit** with `ran_at >= last_edit_at` and no weakened/skipped test trickery. | Repo, commit SHA, exact command, exit code `0`, UTC timestamp, file/line or test counts. |
| `partially_verified` | Subset of claims verified; remaining checks missing, skipped, or blocked. | Explicit split of passed evidence vs missing/skipped items. |
| `documentation_only` | Claimed in `README.md`, `idea/`, or architecture docs without matching runtime/test proof. | Document path + line number + missing code/test link. |
| `agent_reported` | Asserted in an exported coding-agent session log or closing summary, not independently reproduced. | Session report path, quoted claim, agent/session ID. |
| `unverified` | No evidence found, optional tool absent (e.g., Semgrep/Trivy missing), or check failed/errored. | Reason skipped or non-zero exit code. |

**Invariant:** Documentation or agent prose can **never** self-promote to `verified`. Any deleted, skipped, or emptied assertion in `git diff` automatically flags the check.

---

## 3. Staged Delivery of All 18 DevPilot Capabilities Inside `M12`

| Increment | Wave | Included Capabilities (of 18) | Acceptance Proof |
|---|---|---|---|
| **M12 / DevPilot MVP (Increment 1)** | **Wave 1A** (10–15 focus-days) | **1.** Repo scanner · **2.** Git change/commit analyser · **3.** AST analyser (tree-sitter) · **4.** Dependency & call-graph builder · **5.** Architecture discovery & Mermaid export · **6.** Deterministic code quality checks (+ optional ruff/mypy) · **8.** Test discovery & test-diff/staleness flagger · **9.** Docs consistency checker (catches mismatches like `README` research claim or missing `sync_agent_rules.py`) · **11.** Module-wise read-only tracker · **18.** JSON/Markdown evidence report generator. | Offline scan of bundled sample repo + `Ppoloju/skylar` produces deterministic JSON/MD report with 5 evidence levels, catches synthetic stale/deleted test & redacted fake secret, zero repo writes/network calls. |
| **DevPilot 1.1 (Increment 2)** | **Wave 1B / 2** (8–12 focus-days) | **7.** Static security analyser (internal rules + optional Gitleaks/Semgrep CE/Trivy read-only adapters) · **10.** Coding-agent session report analyser (parses exported JSONL/Markdown session transcripts, compares claimed vs Git/test reality) · **14.** Offline open-source reference intelligence register (curated Part 3 register with licences & access dates, zero auto-install). | Accurately flags unverified claims in a synthetic multi-tool session report; missing optional scanners degrade to `unverified`, never pass. |
| **DevPilot 1.2 (Increment 3)** | **Wave 2 / 3** (7–13 focus-days) | **12.** Cross-repository dependency analyser (Code System Graph style: `exact | inferred | ambiguous | unknown` edges) · **13.** Stage C/D integration readiness checker (validates `README`, `contracts/`, `/health`, `/capabilities`, licence docs) · **15.** History & ADR/decision tracker · **16.** Regression detector across commits · **17.** Deterministic next-task recommender (ranks unblocked roadmap tasks by dependency & evidence gaps). | Cross-repo scan across `skylar` + Wave 1 module repos accurately marks ambiguous links and blocks integration readiness when Stage C evidence is missing. |
| **Optional Later (Requires New Approval)** | **Wave 3+ (if approved)** | Optional local LLM explanation (`repo.explain` via `E03`, labelled `model_explanation` — non-evidence). | Never modifies severity, permissions, or verification status. |

---

## 4. Non-Negotiable Read-Only & Security Guardrails

DevPilot **must remain strictly read-only by default**:
- **Forbidden operations:** No `edit_file`, `write_file` on target repos, `git add/commit/merge/rebase/push/reset/clean`, `npm/uv install` on scanned repos, executing repo scripts/setup hooks, or network fetches from repo URLs.
- **Allowed operations:** Fixed-arg read-only Git commands (`status`, `log`, `diff`, `show`, `rev-parse`, `ls-files`), path-guarded file reads inside configured roots (blocking symlink escape & traversal), static tree-sitter parsing, and writing DevPilot's own SQLite/JSONL evidence store under its isolated data dir (`${SKYLAR_HOME}/modules/m12`).
- **Secret Hygiene:** Skip `.env*`/key files at ingestion; redact secret patterns before storing findings or emitting reports.
- **No Vault/DB Access:** DevPilot reads central `skylar` repository files as a git working tree (or read-only path), never reading `backend/data/skylar.db` or `backend/.env`.

---

## 5. How DevPilot Coordinates the Six-Tool Workflow Without Becoming a 7th Coding Agent

1. **Pre-Task Briefing:** Before assigning a Task Packet to Freebuff/Devin/Copilot/Antigravity/Jules, the human runs `devpilot next-tasks` and `devpilot scan` to confirm dependencies, file scopes, and baseline test status.
2. **Post-Task Audit (`agent_reported` -> `verified`):** When a tool finishes on a branch, DevPilot ingests the exported session report (`Capability 10`), inspects `git diff` (`Capability 2`), checks for deleted/skipped tests (`Capability 8`), checks doc drift (`Capability 9`), and cross-checks against actual post-edit test/CI logs (`Capability 18`).
3. **Integration Gatekeeper:** Before central `skylar` pins a new module release (`Stage D/E`), `devpilot contract-check` (`Capability 13`) verifies all 16 required repository artifacts and Stage C evidence exist.
4. **Zero Autonomous Edits:** Because DevPilot can never edit code or commit, it has zero authority conflicts with the six coding tools — it acts purely as an **independent inspector and evidence ledger**.
