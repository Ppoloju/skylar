# DevPilot architecture

Status: **proposed internal architecture for the DevPilot subsystem inside M12 `skylar-module-software-engineering`**. No code exists yet.

## 1. Design principles

1. Evidence before opinion.
2. Read-only by default and enforced by construction.
3. Deterministic static analysis first; optional LLM explanation second.
4. Local-first and offline by default.
5. One graph/index serving CLI, HTTP API and reports.
6. Untrusted repository content is data, never executable instruction or code.
7. No silent cross-module ownership.

## 2. Component diagram

```mermaid
flowchart TB
  U[User / central SKYLAR / CLI] --> API[DevPilot API and CLI]
  API --> ORCH[Analysis orchestrator]
  ORCH --> CFG[Scope and policy guard]
  ORCH --> COL[Read-only collectors]
  COL --> GIT[Git collector]
  COL --> FS[File and manifest collector]
  COL --> SESS[Coding-agent session report collector]
  COL --> TOOLS[Optional tool adapters]

  GIT --> NORM[Normalisers and evidence store]
  FS --> PARSER[Language parsers / tree-sitter]
  SESS --> NORM
  TOOLS --> NORM
  PARSER --> GRAPH[Code and dependency graph]
  PARSER --> NORM
  GRAPH --> ANALYSERS[Analysers]
  NORM --> ANALYSERS

  ANALYSERS --> ARCH[Architecture and docs consistency]
  ANALYSERS --> QUAL[Quality and static security]
  ANALYSERS --> TEST[Test impact and evidence checks]
  ANALYSERS --> INTEG[Contract and integration readiness]
  ANALYSERS --> REG[Regression detector]

  ARCH --> STORE[(Evidence store: SQLite + JSONL)]
  QUAL --> STORE
  TEST --> STORE
  INTEG --> STORE
  REG --> STORE

  STORE --> REPORT[Report generator]
  STORE --> TRACK[Module tracker and next-task recommender]
  STORE --> LLM[Optional local LLM via E03]
  REPORT --> OUT[JSON + Markdown + evidence index]
  TRACK --> OUT
```

## 3. Layers and packages

Suggested internal packages inside M12:

```text
src/module_package/
  api/                 HTTP routes and request schemas
  cli/                 command line entry points
  core/                config, logging, redaction, path safety, errors
  contracts/           common module contract + DevPilot report schema
  devpilot/
    collectors/        git, filesystem, manifests, session reports
    parsers/           tree-sitter and language adapters
    graph/             symbols, dependencies, calls, cross-repo links
    analysers/         architecture, quality, security, tests, docs
    evidence/          evidence IDs, timestamps, status model, store
    reports/           JSON/Markdown builders
    tracking/          module tracker, regression, next-task recommender
    adapters/          optional pytest, Semgrep, Gitleaks, Trivy, parser tools
    demo/              bundled tiny sample repo and synthetic session report
```

Keep the package split only where it reduces complexity. The CLI and API call the same service layer so results are consistent.

## 4. Read-only trust boundary

The default DevPilot runtime may use only:

- Git read commands (`status`, `log`, `diff`, `show`, `rev-parse`, `ls-files`) with fixed arguments and timeout.
- File reads inside the approved repository root, with real-path checks against symlink escape.
- Static parsers and static tools.
- Local write of DevPilot's own evidence store and report output under its configured data directory.

The default runtime must not call:

- `git add`, `commit`, `checkout`, `merge`, `rebase`, `reset`, `push`, `clean` or any write command;
- package installers or build scripts from the inspected repository;
- repository test code except when the user explicitly asks DevPilot to run a checked test command in an isolated workspace;
- shell interpolation from repository content;
- network fetches from repository URLs.

Running tests is a **controlled action**, not normal scanning. The first version should record last-run evidence supplied by E08/CI or a user-run command. If DevPilot later runs tests itself, it must use an explicit capability, allow-listed command template, sandbox/workspace, timeout, no network by default and clear approval. Test execution must never be hidden inside a "scan".

## 5. Evidence store

Use SQLite for structured data and JSONL for append-only raw event summaries. Proposed tables:

| Table | Key fields |
|---|---|
| `scan_runs` | `run_id`, repo, commit, branch, dirty, started_at, finished_at, config_hash, tool_versions |
| `repositories` | `repo_id`, path, remote_id (optional, redacted), language list, default branch |
| `files` | `file_id`, repo_id, path, language, hash, size, generated flag |
| `symbols` | `symbol_id`, file_id, name, kind, start_line, end_line, language |
| `edges` | `edge_id`, repo_id, from_ref, to_ref, kind, confidence (`exact`, `inferred`, `ambiguous`, `unknown`), evidence |
| `findings` | `finding_id`, run_id, category, severity, title, evidence_level, file_id, line, rule_id, tool, confidence |
| `test_evidence` | `evidence_id`, repo, commit, test_id, command, exit_code, collected counts, ran_at, last_edit_at, stale flag, test_diff_summary |
| `claims` | `claim_id`, source (session report/doc), statement, claimed_status, verification_level, evidence_ids |
| `modules` | `module_id`, repo, status, gaps, last_verified_commit, acceptance checklist |
| `decisions` | `decision_id`, source ADR/report, date, status, linked files/commits |
| `reports` | `report_id`, run_id, format, path, generated_at, schema_version |

Rules:

- Evidence rows are immutable after a run; re-analysis creates a new run.
- Findings point to evidence IDs. Do not store only free text.
- Raw secret-like values are dropped at collection time, not hidden later.
- Report paths can be displayed to the local user; do not send absolute paths outside the local report unless the user asks.

## 6. Analysis flow

```mermaid
sequenceDiagram
  participant User
  participant API as DevPilot API/CLI
  participant Guard as Scope/Policy guard
  participant Git as Read-only Git
  participant Parse as AST/Graph
  participant Analysers
  participant Store as Evidence store
  participant Report

  User->>API: scan repo(s) / capability request
  API->>Guard: validate path, scope, read-only mode, limits
  Guard-->>API: accepted scope
  API->>Git: status/log/diff (fixed args, timeout)
  API->>Parse: parse allowed files, build symbols/graph
  Git-->>Store: commit and change evidence
  Parse-->>Store: symbols and graph edges
  API->>Analysers: run architecture, quality, security, tests, docs checks
  Analysers->>Store: findings with evidence IDs and levels
  API->>Report: build JSON and Markdown
  Report->>Store: read evidence and findings
  Report-->>User: report + verification table + next tasks
```

## 7. Analyser details

- **Repository scanner:** ignore `.git`, secrets, configured large folders, binaries, model weights and vendor caches by default. Report skipped files and reasons.
- **Git analyser:** detect uncommitted changes and untracked files; compare changed files with a coding-agent claim. Never rewrite history.
- **AST and dependency analyser:** tree-sitter grammars; unresolved references stay `unknown`; no guessed link becomes `exact`.
- **Architecture discovery:** group by directories, packages, entry points and contract endpoints. Generate Mermaid from stored nodes/edges, not hand-written pictures.
- **Quality/static security:** internal deterministic checks first. Optional adapters call tools like Ruff, mypy, Semgrep CE, Gitleaks or Trivy if installed. Record tool version, command template and exit code. If a tool is missing, mark `unverified`, not passed.
- **Test impact:** map changed files to tests through imports/naming; compare test diffs; flag skipped/deleted/emptied assertions; require `ran_at >= last_edit_at` for verified passes.
- **Docs consistency:** compare README/docs claims (commands, paths, features, endpoints, test counts) with the index. Never edit docs automatically.
- **Session report analyser:** accept a user-supplied exported session file. Parse claims, extract file paths/commands/tests, link to Git/test evidence. Do not trust agent narration.
- **Cross-repo analyser:** read manifests, API contracts and schema descriptors. Link only with explicit identity evidence; show `ambiguous` and `unknown` separately. This follows the Code System Graph pattern.
- **Integration readiness:** check required standalone files, health/capabilities responses, contract version, auth tests, egress tests, docs, licence and resource declaration against Part 2 Stage C/D criteria.
- **Open-source reference intelligence:** local curated register plus cached metadata. Do not auto-install or auto-update references. Show licence and access date.
- **History/decisions:** index ADR headings, links and supersession notes; link to commits only when the evidence is explicit.
- **Regression detection:** compare two runs by commit and config; report new failures/findings/API changes and removed evidence.
- **Next-task recommender:** deterministic priority from roadmap order, unmet acceptance criteria, blocked dependencies, risk and evidence gaps. LLM may explain but not change the ranking without a recorded rule.

## 8. Optional local LLM use

An LLM is optional and never used for base scanning.

- Runs through E03 or a compatible local provider.
- Off by default.
- Sends only selected, redacted findings or summaries, not whole private repositories.
- Prompt includes untrusted repository/doc text through the untrusted-content boundary.
- Output is labelled `model_explanation`, not evidence.
- Must not decide permission, severity or verification status.

## 9. HTTP and CLI interface

The M12 service follows the common module contract (`/health`, `/capabilities`, `/v1/execute`, `/v1/status/{task_id}`, cancel). Suggested capabilities:

| Capability | Mode | Risk | Purpose |
|---|---|---|---|
| `repo.scan` | async | read | Run static scan and evidence collection |
| `repo.report` | sync/async | read | Return stored JSON/Markdown report |
| `repo.compare` | async | read | Regression compare two runs/commits |
| `session.analyse` | async | read | Analyse an uploaded/exported agent session report |
| `contract.check` | async | read | Check integration readiness against contract files |
| `repo.next_tasks` | read | read | Return ranked next tasks with reasons |
| `repo.explain` | read | read (optional LLM) | Explain a finding; labelled non-evidence |

A CLI mirrors the same capabilities for local use, for example `devpilot scan <path> --format markdown`, `devpilot compare ...`, `devpilot contract-check ...`. CLI and API must share validation and redaction code.

## 10. Security and failure handling

- Bind `127.0.0.1` by default; module bearer token even on loopback when integrated.
- Path allow-list comes from configured repository roots. Reject path traversal and symlink escape.
- Redact secrets at ingestion. Skip secret files and do not store their content.
- Do not render raw HTML from analysed docs in reports. Escape Markdown/HTML.
- Tool adapters run with fixed argument arrays, timeouts, output size limits and no shell.
- One failed parser/tool becomes a finding (`tool_failed`/`unverified`), not a crash.
- No network by default. Reference lookup and optional LLM are explicit modes.
- Do not print absolute paths in logs if avoidable; local report may show repo-relative paths.
- Never share the central vault, DB, module tokens or user master token.

## 11. Test strategy

- Unit tests for path guard, redaction, evidence status upgrade rules, Git parser, AST adapters, test-diff checks and report schema.
- Fixture repositories with synthetic bugs, stale test claims, deleted tests, skipped tests, unresolved imports, symlinks, binary files, oversized files and fake secret strings (non-real values).
- Golden JSON reports checked for stable output.
- Read-only enforcement test: snapshot file mtimes/hashes and Git status before/after scan; monkeypatch/write guard confirms no write command is called.
- Offline test with sockets guarded.
- Contract test against the common module contract.
- Performance demo on the bundled sample repo; target well under a few minutes on the laptop without a model.
- Optional adapter tests are skipped cleanly when the tool is absent.

## 12. Delivery slices

1. **M12/DevPilot MVP:** repo scanner, Git analyser, basic AST/import graph, test discovery, docs consistency, evidence store, JSON/Markdown report, read-only enforcement. No LLM.
2. **DevPilot 1.1:** session report analyser, stale/deleted/skipped test detection, optional pytest/Semgrep/Gitleaks/Trivy adapters, reference register.
3. **DevPilot 1.2:** cross-repo dependency graph, integration readiness checker, regression compare, module tracker and next-task recommender.
4. **Later, only if approved:** optional LLM explanation, richer language parsers, patch proposals in isolated worktrees with explicit approval. Never automatic commit/merge/deploy.

## 13. Mapping to the 18 capabilities

| Capability area | Component |
|---|---|
| 1–2 Repository/Git | collectors, Git analyser |
| 3–4 AST/dependency/call graph | parsers, graph builder |
| 5 Architecture discovery | graph + architecture analyser + Mermaid exporter |
| 6–7 Quality/security | internal rules + optional secure tool adapters |
| 8 Test discovery/impact | test analyser + test evidence table |
| 9 Docs consistency | docs checker |
| 10 Session report | session collector + claim/evidence matcher |
| 11 Module tracker | tracker view over evidence store |
| 12 Cross-repo dependencies | multi-repo graph linker |
| 13 Integration readiness | contract checker |
| 14 OSS reference intelligence | local reference register |
| 15 History/decisions | ADR/decision indexer |
| 16 Regression detection | run comparator |
| 17 Next-task recommendation | deterministic recommender |
| 18 Reports/evidence | report generator + evidence index |
