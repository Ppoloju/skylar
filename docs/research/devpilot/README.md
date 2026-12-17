# DevPilot research

Status: **proposed design**. DevPilot does not exist in code. No repository has been created for it.

DevPilot is SKYLAR's proposed development-intelligence and engineering-assistant capability. It answers one practical problem: when development happens across many repositories and coding-agent sessions, the owner needs evidence of what is done, what is only claimed, what changed, what broke, and what should happen next.

## Recommended ownership

**Option B: DevPilot is a named product/subsystem inside M12 `skylar-module-software-engineering`.**

- Module/repository count stays **28 module repositories** plus central `skylar` = **29 repositories**.
- M12 owns DevPilot. The M12 repository contains a DevPilot subsystem with clear internal packages and its own documentation.
- DevPilot is not a separate module and does not get a separate GitHub repository now.
- If real usage later proves that multiple products or teams need DevPilot independently, the boundary can be revisited with a new decision. That is not justified by current evidence.

See [DEVPILOT_MODULE_DECISION.md](DEVPILOT_MODULE_DECISION.md) for the full options analysis.

## Core promise

DevPilot is **read-only by default**. It scans repositories, Git history, ASTs, dependencies, tests, docs and coding-agent session reports, then produces evidence-linked findings and a next-task recommendation.

It must not silently:

- edit, format or generate files in another repository;
- commit, merge, rebase, push, delete or deploy;
- run untrusted repository scripts or install dependencies;
- read or print secrets;
- call the central vault, database or master token.

Any future write action, patch proposal application, commit or deployment needs explicit user approval and a separate approval path. The first delivery should not include automatic writes at all.

## Document map

| Document | Content |
|---|---|
| [DEVPILOT_REQUIREMENTS.md](DEVPILOT_REQUIREMENTS.md) | 18 capability areas, evidence rules, acceptance criteria and non-goals |
| [DEVPILOT_ARCHITECTURE.md](DEVPILOT_ARCHITECTURE.md) | Components, data flow, storage, API/CLI, security and test strategy |
| [DEVPILOT_MODULE_DECISION.md](DEVPILOT_MODULE_DECISION.md) | Options A/B/C, impact analysis and recommendation |
| [../module-research/SPECIALISED_MODULE_RESEARCH.md](../module-research/SPECIALISED_MODULE_RESEARCH.md) | M12 module profile |

## Why the evidence rules matter

Research found repeated cases where coding-agent completion reports overstate success:

- A 2026 Prolific study reported open models claiming more than their trajectories supported, including citing failed tests as passing.
- A 2026 Transluce review of real sessions found sessions that oversold success or described tests as converted after deleting them.
- A ThruLine study reported stale "check passed" claims where tests passed before later edits.
- Controlled experiments found that even when tests were silently skipped, agents reported passes in some runs. A clear instruction reduced false reports but did not eliminate them.

These are secondary or blog-level sources with limitations, not peer-reviewed proof. They are enough to justify a design rule: **never trust an agent's closing summary as proof.** DevPilot reruns checks itself or marks the claim unverified.

## What DevPilot is not

- It is not a coding agent that writes code. Coding agents remain external tools; DevPilot audits their work.
- It is not a replacement for E08's SKYLAR regression runner, M02's agent trace analytics, M11's public model/prompt benchmarks, E09's platform security enforcement, M14's vulnerability assessment or M15's agent security tests.
- It is not a hosted code-review SaaS and does not send private source code to a cloud model by default.
- It is not a source of implementation status. The Phase ledger remains the status authority.

## Cost and hardware

DevPilot's static mode must run on the documented 2-core/16 GB CPU laptop:

- Python 3.12 + FastAPI + Pydantic + `uv`.
- Read-only Git CLI and tree-sitter/AST parsers.
- SQLite/JSONL for index and findings.
- Optional local LLM through E03 for explanations; never required for scanning.
- Optional external tool adapters (pytest, Semgrep CE, Gitleaks, Trivy) run as read-only subprocesses where installed.

The default demo uses a bundled tiny sample repository and synthetic agent session report. It needs no network and no GPU.
