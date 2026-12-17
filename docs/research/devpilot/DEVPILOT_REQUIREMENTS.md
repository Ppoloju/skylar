# DevPilot requirements

Status: **proposed requirements inside M12**. Every capability is read-only unless a later, separately approved write workflow says otherwise. All findings need evidence.

## 1. Evidence model

Every finding, status and recommendation carries one of these verification levels:

| Level | Meaning | Minimum evidence |
|---|---|---|
| `verified` | Checked by DevPilot and passed on the current commit | Commit ID, command, exit code, timestamp, file paths and line numbers or test result |
| `partially_verified` | Some claims or checks passed; others missing or out of scope | List of passed and missing evidence |
| `documentation_only` | A document or README claims it; no code/test proof found | Document path, section or line, and the missing evidence type |
| `agent_reported` | A coding-agent session report says it; not independently checked | Session report path, quoted statement, agent/session ID if available |
| `unverified` | No reliable evidence found or check could not run | Reason the check was skipped or failed |

Rules:

1. A finding cannot be upgraded without evidence. Documentation and agent statements never become `verified` by wording alone.
2. Tests count only if they ran **after the last relevant file change** and their output is captured. Stale passes are marked `agent_reported` or `unverified`.
3. DevPilot checks test-file changes for deleted, skipped, emptied or weakened tests. It compares test diffs and reports them.
4. Every finding includes: repo, commit/working-tree state, file path(s), line numbers where possible, evidence type, command or tool, timestamp, and confidence.
5. "Unknown" is a valid result and must stay visible.
6. Secrets and private content are redacted before storage or report output.

## 2. The 18 capability areas

| # | Capability | Required inputs | Output / evidence | Priority |
|---|---|---|---|---|
| 1 | Repository scanner | Local repo paths, Git metadata, ignore rules | Repo inventory, languages, manifests, size, branch/commit, uncommitted changes; file paths only | MVP |
| 2 | Git change and commit analyser | Git log, diff, status, branch/tag refs | Changed files, diff hunks, author/date, commit IDs, uncommitted work, scope vs claimed changes | MVP |
| 3 | Source-code and AST analyser | Source files, tree-sitter grammars | Symbols, imports, definitions, references, file/line evidence, syntax-error list | MVP |
| 4 | Dependency and call-graph analyser | AST symbols, manifests/lock files, optional import resolver | Internal call graph, module dependency graph, third-party dependency list, unresolved edges marked; no code execution | MVP |
| 5 | Architecture discovery and diagram generation | Graph, directories, config, docs | Component/package graph, entry points, Mermaid diagrams, proposed-vs-actual differences | MVP |
| 6 | Code quality analyser | Static metrics and optional tools (ruff/mypy/ESLint if installed) | Complexity, lint/type findings, dead code/duplicate signals, command/version/exit code | MVP |
| 7 | Static security analyser | Source, manifests, Git diff; optional Semgrep/Gitleaks/Trivy adapters | Findings with rule ID, severity, file/line, tool version; secret values never stored | Wave 1 |
| 8 | Test discovery and test-impact analysis | Test files, AST, changed files, optional run request | Test list, affected tests, last-run evidence, test diff, skipped/deleted/weakened test flags | MVP |
| 9 | Documentation consistency checker | README/docs, code graph, API routes/config | Claimed vs found features, missing docs, stale paths/commands/status, line references | MVP |
| 10 | Coding-agent session report analyser | Exported session/report files (JSONL/Markdown) selected by user | Claimed actions, files touched, tests claimed vs observed, unverified claims, timestamps | Wave 1 |
| 11 | Module-wise development tracker | Module map, evidence store, ledger reference (read-only) | Per-module status with evidence level, gaps, blocked checks, last verified commit | MVP |
| 12 | Cross-repository dependency analyser | Multiple repos, manifests, API/event/schema descriptors | Cross-repo edges with exact/ambiguous/unknown confidence; no forced links | Wave 2 |
| 13 | Integration readiness checker | Contract schemas, `/capabilities` snapshots, registry config, tests | Pass/fail checklist for Stage C/D readiness, missing contract fields, incompatible versions | Wave 2 |
| 14 | Open-source reference intelligence | Curated reference register/cache (no live network by default) | Licence, maintenance snapshot, pattern/reuse verdict, source URL and access date; not a package installer | Wave 1 |
| 15 | Development history and decision tracking | ADRs, decisions, commits, reports | Decision timeline, superseded choices, links from decision to code/commit; read-only | Wave 2 |
| 16 | Regression detection | Baseline and current analysis runs, tests, metrics, findings | New failures, new security findings, quality drops, changed public APIs, stale claims | Wave 2 |
| 17 | Next-task recommendation engine | Evidence gaps, dependency order, blocked items, roadmap, acceptance criteria | Ranked next tasks with reason, prerequisites, risk and evidence needed | Wave 2 |
| 18 | Report generation and evidence collection | All findings and commands | JSON + Markdown report, evidence index, exact commands/exit codes, timestamps, redacted paths | MVP |

"MVP" means the smallest useful first delivery inside M12. "Wave 1" and "Wave 2" are relative DevPilot increments, not calendar promises.

## 3. Required report sections

A standard DevPilot report contains:

1. Scope: repo/repos, commit(s), branch, uncommitted state, time window, config and tool versions.
2. What changed: files, commits, diffs, untracked files (redacted where needed).
3. Claimed vs observed: coding-agent claims and independent evidence.
4. Tests: commands, exit codes, counts, skipped/failed tests, last-run timestamp vs last-edit timestamp, test-file diff.
5. Quality: lint/type/metric deltas.
6. Security: static findings and secret-scan result, no secret values.
7. Architecture and dependencies: diagrams, new/changed edges, unresolved links.
8. Contract/integration readiness: checklist and missing items.
9. Verification table: each capability/claim marked with one of the five evidence levels.
10. Risks and limitations: checks that did not run and why.
11. Recommended next tasks: ordered, with prerequisites and evidence needed.
12. Evidence appendix: file paths, line numbers, command outputs (redacted), commit IDs, timestamps.

## 4. Non-functional requirements

- **Read-only default:** enforced in code and tested; no write/commit/merge/deploy methods in the default profile.
- **Portable:** runs on Windows 11 with Python 3.12 and `uv`; no Docker/GPU required.
- **Deterministic static path:** same commit + config + tool versions produce the same findings, except timestamps.
- **Offline by default:** no outbound network. Reference intelligence uses a local curated register. Optional network lookup must be explicit and allow-listed.
- **Safe parsing:** untrusted repo files are data. Do not execute repo scripts, build hooks, package installs or notebook cells during analysis.
- **Secret-safe:** skip or redact secret-like files, never put credential values in logs/findings/reports.
- **Bounded:** per-repo file count/size limits, scan timeouts, ignore rules, no symlink escape.
- **Traceable:** every finding links to source evidence.
- **Extensible:** parser/tool adapters with clear interface and failure isolation.
- **Local-first:** source stays on the machine; optional LLM use sends only selected, redacted context and requires explicit configuration.

## 5. Acceptance criteria

DevPilot passes its first verification when all are true:

- [ ] A bundled sample repository is scanned offline with no network and no GPU.
- [ ] Output includes repository inventory, Git changes, AST symbols, dependency graph, test discovery, docs consistency and a verification table.
- [ ] Every finding has file/line or command evidence and one of the five evidence levels.
- [ ] A synthetic stale test-pass report is correctly marked not verified.
- [ ] A deleted/skipped test is flagged.
- [ ] A synthetic secret fixture is redacted and no value appears in logs, JSON or Markdown.
- [ ] Static analysis does not execute repository code or install dependencies.
- [ ] Path traversal, symlink escape and oversized file cases fail safely.
- [ ] Two consecutive runs on the same clean commit produce matching static findings (except timestamps).
- [ ] Markdown and JSON reports are valid and reference the same evidence IDs.
- [ ] Read-only tests show no repository modification and no Git write command is called.
- [ ] Clean clone installs with `uv sync`, runs tests, and passes `/health`, `/capabilities` and one capability.

## 6. Explicit non-goals for the first delivery

- No automatic code edits, commits, merges, pushes or deployments.
- No autonomous coding agent.
- No remote code upload or cloud LLM by default.
- No full semantic code understanding in the first version; deterministic AST/graph evidence comes first.
- No vulnerability exploitation or live cloud inspection.
- No replacement of E08/M02/M11/E09/M14/M15.
