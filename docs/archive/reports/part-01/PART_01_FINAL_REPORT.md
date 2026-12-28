# SKYLAR Part 1 Audit Report

Audit only. I changed no files, ticked no boxes, and committed nothing.

---

## A. Overall SKYLAR condition

- **Current development stage:** A working local prototype (`v0.1-prototype`). The official ledger records Phases 0–11 as done, with open items, hardening tasks 1–24 complete, and Phase 12 partly started (12.1–12.4 done; 12.5–12.8 open).
- **What is actually working (from code and passing checks):** streaming chat with saved history; local Ollama and cloud provider routing; model selection; voice in and out; avatar and desktop companion; scoped memory; document upload and cited Q&A; five agents, task board, coordinator, budgets and audit log; approval-gated tools with workspace confinement and command allowlist; export and delete controls; encrypted backup; kill switch; per-device tokens; TLS configuration; responsive phone layout.
- **What remains incomplete or disconnected:**
  - **Web research is not reachable from the API or UI.** `research.pipeline` exists and is tested, but `main.py` only imports `PageFetcher`. There is no `/api/research` route, no research method in `/api/chat`, and no research view in `App.tsx`. So the README claim "Web research. Answers carry numbered links" is not true for the running app.
  - Phase 6B Figma artwork (6B.1–6B.7) and the real-microphone avatar proof remain open.
  - Phase 12.5–12.8 (PWA, full small-screen patterns, Android plan, updated threat list) are not done, and Gate 12 is open.
  - PostgreSQL is untested on this machine; only SQLite has been exercised here.
- **Architecture quality:** Good modular monolith. Clear package boundaries (`core`, `llm`, `tools`, `memory`, `voice`, `research`, `skylar_agents`, `presence`, `skylar_api`), strict mypy, frozen lock files, generated OpenAPI types, and a strong untrusted-text type. The main weakness is that the research package is not wired into the app.
- **Overall maturity:** Solid prototype, good security discipline for a single-user local app, but the official check currently fails because of uncommitted work.

---

## B. Implementation status by phase

| Phase | Ledger status | Audit finding |
|---|---|---|
| 0 | Partial (by ADR-009) | WSL/virtualization/VS Code Python extensions boxes open; Docker retired; native Windows setup evidenced. Matches ADR-009. |
| 1 | Complete | Repository, tooling, CI, gitleaks hook and ADR present and active. |
| 2 / 2A | Complete | Reference notes, exclusions and ADRs referenced; `reference/` is ignored. |
| 2B | Complete | Walking skeleton, `tasks.py`, `.gitattributes`, gitleaks checksum, benchmark evidence exist. |
| 3 | Complete | `core`, `llm`, `tools` present; mypy passes on 63 files; tests cover config, logging redaction, permissions, audit, router fallback. |
| 4 | Complete | FastAPI app, SQLite/PostgreSQL URL handling, Alembic migrations, token auth, CORS, body/rate limits, streaming chat, context summary. Tests pass. |
| 5 | Complete | React/Vite app, SSE streaming, conversation list, model selector, approval panel, activity, settings, stop button, Vitest and Playwright pass. |
| 6 | Complete except 6.8 | Voice interfaces, faster-whisper, Piper, push-to-talk UI, speech playback, microphone indicator and benchmark exist. Wake word (6.8) open as documented. |
| 6B | Partial | Code-drawn `SkylarAvatar`, six poses, mouth analyser, reduced motion, tests pass. Figma tasks 6B.1–6B.7 and Gate 6B real-microphone proof remain open, correctly. |
| 6C | Complete | `packages/presence`, `scripts/companion.py`, tests and self-test present. Documentation claim in 6C.4 is questionable: README has no "Desktop companion" section or `companion` command row (search found none). |
| 7 | Complete except 7.1 | Memory, embeddings, hybrid retrieval, document ingestion, citations, untrusted document fencing, evaluation script and tests exist. pgvector remains deferred by ADR-015. |
| 8 | Ledger says complete; **runtime incomplete** | `research.search`, `fetch`, `pipeline`, `verify`, `cache` and tests exist. **No API route and no UI use the pipeline.** The egress-audit follow-up box is still unticked even though hardening task 16 claims a research egress test exists. |
| 9 | Complete | Agent loop, seven built-in tools, permission gate, approvals API, Ask/Assist modes, security tests and ADR-018 exist. |
| 10 | Complete | Agent specs, skills, registry, task board, runner, runs table, memory write rules, budgets, coordinator, five agents and UI exist. Tests pass. |
| 11 | Complete with recorded limits | Clean-check script, encrypted backup, export/delete, security audits, licence review, acceptance checks and release notes exist. Security headers are present, but the claimed HSTS header is missing. |
| 12 | In progress | 12.1 responsive layout, 12.2 bind allow-list, 12.3 TLS, 12.4 device tokens exist and tests pass. 12.5 PWA, 12.6 full small-screen patterns, 12.7 Android and 12.8 threat-list update are open. Gate 12 open. |

**Honest ledger issues:** the per-phase boxes mostly match the code, but the runtime research gap means Phase 8's completion does not mean the feature is available in SKYLAR itself.

---

## C. Existing functionality

| Area | Actual state |
|---|---|
| Chat and conversation | Functional: streaming, saved history, context summary, Stop, memory and document citations. |
| Local LLM and model management | Functional: Ollama, cloud fallback, router with budget, timeout, retry, model catalogue and selection. |
| Agent routing and orchestration | Functional: task board, coordinator, five agents, run records, limits. |
| Memory and knowledge | Functional: scoped memories, proposals, hybrid retrieval, document upload, citations, delete/export. |
| Document intelligence / RAG | Functional for PDF/DOCX text; not full layout/OCR. |
| Voice | Functional with Whisper and Piper; browser microphone path is component-tested, not proven with a real microphone exchange. |
| Tool execution and permissions | Functional: workspace guard, sensitive-file deny list, risk policy, approvals, audit, allowlisted argv-only commands, resolved executable path, taint/lethal-trio guard. |
| Web research and injection protection | Packages and tests are strong, but **not exposed in the running API or UI**. |
| Evaluation and benchmarking | Scripts exist: retrieval, agent eval, memory comparison, model comparison, prompt curve, voice benchmark. Some are untracked. |
| Security, privacy and audit | Strong local controls: token, device tokens, loopback default, CSP and related headers, gitleaks, log redaction, kill switch, encrypted backup. Plaintext database is a documented accepted risk. |
| Data persistence and backup recovery | SQLite works; backup/verify/restore with AES-256-GCM works in tests and was documented as live-tested. PostgreSQL path untested here. |
| Frontend and UX | Functional: chat, agents, memory, knowledge, activity, settings, token gate, mobile responsive CSS. |
| Desktop presence and avatar | `SkylarAvatar` in web app and tkinter companion both exist; Figma art not built. |
| Integration and automation | No Gmail, calendar, scheduler, browser automation or vision; correct for prototype scope. |

---

## D. Technical and security assessment

**Confirmed failures / blockers**
1. `cd backend && uv run python scripts/tasks.py check` **fails at ruff** because two untracked scripts break lint and format:
   - `backend/scripts/eval_memory.py`: import order, two `zip()` checks, line too long, format drift.
   - `backend/scripts/model_compare.py`: two lines too long, format drift.
   The check then stops before mypy and pytest because `tasks.py check` short-circuits.
2. Because of that, the repository is not currently in a clean "four checks pass" state, even though mypy and pytest pass when run separately.

**Confirmed documentation mismatch**
3. **HSTS is documented but absent.** Phase 11.5 says `headers.py` sends `Strict-Transport-Security`; search found no `Strict-Transport`/HSTS in `backend/`. `headers.py` sends five headers, not six.
4. **Web research is described as working in README but has no route or UI.** `SEARXNG_URL` is configured, and `ResearchPipeline` exists only in `packages/research`; `main.py` never constructs it.
5. **Stale status documents:** `idea/README.md` still says Phases 0–7 done with 257 tests; `part-05` progress table still says Phase 8 is next and Phases 9–10 not started; current suite has 726 collected tests. This is historical staleness, not a ledger edit.
6. **Internal contradiction in Part 6 follow-up table:** row 11 "Placeholder avatar" says "Not started", while its detailed checkbox is `[X]`. Row 5 "Egress audit" says "Not started", while its detail says the chat half is done and a research egress test is later recorded.
7. **README gaps:** no Desktop companion section, no `companion` script row, no TLS/phone setup instructions, and no export/delete API rows despite Phase 6C.4 / 11.3 claims.
8. **Anthropic key is read but unused:** `ANTHROPIC_API_KEY` is loaded into `Settings` and redacted, but no Anthropic provider exists; only OpenAI-style cloud calls are implemented.

**Confirmed strengths**
- `secrets.compare_digest` is used for token comparison.
- Device tokens store SHA-256 hashes only.
- Workspace path resolution handles traversal, absolute paths, drive-relative paths, UNC, env-var names, 8.3 names, and sensitive-file names before approval.
- `run_command` uses `create_subprocess_exec`, allowlist, timeout, output cap, reduced env and resolved executable path.
- Untrusted text has no raw accessor; `QuotedText` can only come from the renderer or tool-output fence.
- Web fetch blocks loopback/private/link-local/reserved/multicast hosts and checks redirects hop by hop.
- Prompt files are loaded by validated names.

**Accepted / residual risks (not newly confirmed vulnerabilities)**
- Database file is plaintext SQLite; README and Appendix F record this.
- `run_command` has no OS sandbox; allowlisted programs can still reach other paths through their own arguments (documented).
- `npm audit --omit=dev` skips dev dependencies.
- `pip-audit` cannot audit the nine local workspace packages.
- No undo for completed file writes.
- Real phone, real microphone, and PostgreSQL paths are not verified on this machine.
- Untracked working-tree files include a modified benchmark file, logs and benchmark data; they must be preserved or handled deliberately.

---

## E. Hardware feasibility

I used `setup/environment.md` as the baseline; I did not re-measure the hardware during this audit.

- The documented Dell Vostro (i3-7100U, 16 GB RAM, no CUDA, Windows 11) can comfortably run `llama3.2:1b`, embeddings, Whisper `tiny.en`, Piper, SQLite and the React page.
- `llama3.2:3b` is slow (~5.5 tok/s) and ~48 s prefill per 1k tokens; use for one-shot work, not voice or long prompts.
- `qwen2.5-coder:7b` and `gemma3n` are batch-only; only one model should be loaded at a time on 16 GB.
- Do not promise concurrent heavy models, Docker/Kubernetes, local 7B+ chat, local training, or local vector/Elasticsearch/Neo4j/Redis stacks. Training belongs on free cloud GPUs, and SentinelMind S2–S6 is a heavy workload for later.
- The latest live benchmark (modified untracked diff in `agent_eval_llama3.2_1b.json`) shows real-world agent runs can be slow and can stop at token budget (`stopped` after 76.6 s), which confirms current `llama3.2:1b` agent reliability is limited.

---

## F. Testing report

**Discovered**
- Backend: 726 collected pytest tests across ~78 test files.
- Frontend: 12 Vitest files / 51 tests.
- Playwright: 14 tests (7 tests × desktop and phone projects), including mouth analyser and responsive tests.
- Scripts: `scripts/clean_check.py`, `scripts/tasks.py security`, gitleaks wrapper, benchmark/eval scripts.
- CI: `.github/workflows/ci.yml` runs backend lint/format/mypy/pytest/coverage/pip-audit and frontend install/OpenAPI drift/Vitest/build/npm audit/Playwright.

**Executed**
1. `cd backend && uv run python scripts/tasks.py check` → **FAILED (exit 1)** at ruff:
   - 6 ruff errors in untracked `scripts/eval_memory.py` and `scripts/model_compare.py`.
   - Because `tasks.py check` short-circuits, its mypy and pytest steps did not run in that invocation.
2. `cd backend && uv run pytest -q` → **PASSED** (exit 0), all tests green with **1 skipped** (the documented Windows symlink case).
3. `cd backend && uv run mypy` → **PASSED**: "Success: no issues found in 63 source files".
4. `cd backend && uv run ruff format --check .` → **FAILED**: 2 files would be reformatted (`scripts/eval_memory.py`, `scripts/model_compare.py`).
5. `cd frontend && npm test` → **PASSED**: 12 files, 51 tests passed.
6. `cd frontend && npm run build` → **PASSED**: TypeScript clean, Vite build succeeded (34 modules, main bundle ~259 kB).
7. `cd frontend && npx playwright test` → **PASSED**: 14 passed (1.2 m), desktop and phone projects.
8. `cd backend && uv run python scripts/tasks.py security` → **PASSED**: pip-audit "No known vulnerabilities found"; npm audit "found 0 vulnerabilities"; nine local workspace packages skipped as not on PyPI.

**Not executed**
- `clean_check.py` not run (fresh archive install/build/server check; too heavy for this audit pass).
- Gitleaks scan not run directly in this pass; CI/pre-commit wiring and prior evidence were inspected, not re-executed.
- Live Ollama/live SearXNG/voice/real-phone checks not run.
- PostgreSQL migrations/tests not run against a server (none installed).

---

## G. SentinelMind status

- `modules/sentinelmind/` contains only specification and planning material:
  - `README.md`
  - `module.yaml` (mock-only, empty allowed hosts, five read-risk tools, ports 8710/8711, heavy workloads)
  - `research.md` (detailed research plan, S1–S6, verified literature notes)
  - `ai/README.md`, `platform/README.md`, `docs/README.md` — all say "Not started".
- No runnable Python, Java, tests, dataset code or adapter exists.
- State is correctly **specified, not built**. It remains isolated, mock-only, and outside the core vault/database. No SentinelMind implementation was started or modified.

---

## H. Specification discrepancies

1. **README vs running app:** README says web research works with numbered links; the API has no research route and the UI has no research panel. `ResearchPipeline` is package-only.
2. **Phase 11.5 vs `headers.py`:** claims six headers including `Strict-Transport-Security`; the file defines only five, and no HSTS exists in the backend.
3. **Part 6 follow-up table vs detailed task:** placeholder avatar marked "Not started" in the table but `[X]` in the detail; egress audit marked "Not started" in the table but "chat half done" in the detail.
4. **Stale overall status:** `idea/README.md` and `part-05` say ~240–257 tests and Phase 8 next / Phases 9–10 not started; actual suite is 726 collected and Phases 9–11 plus part of 12 are implemented.
5. **Phase 6C.4 documentation claim:** says README has a scripts table row, "Desktop companion" section and tree update; those README sections/rows are absent.
6. **Phase 11.3 README claim:** says README gains export/delete API rows; those rows are absent.
7. **Untracked working tree breaks the prescribed check:** `eval_memory.py` and `model_compare.py` are not committed and are not formatted/linted to project standards.
8. **Modified benchmark:** `idea/benchmarks/agent_eval_llama3.2_1b.json` has uncommitted live-run changes, including one task ending `stopped` at the token budget; not reflected in committed docs.
9. **Phase 8 "no tool call" gate limit:** documented as proven without tools in the loop; with Phase 9 tools now present, a full live end-to-end hostile-page-through-tool-gate check is not recorded.
10. **Anthropic configuration:** `ANTHROPIC_API_KEY` exists in settings/example but no provider uses it.

---

## I. Recommended next development direction

1. **Restore the clean check first.** Decide what to do with the untracked `eval_memory.py` and `model_compare.py` (format/fix or move out of tracked scripts), then rerun `uv run python scripts/tasks.py check` until all four gates pass. Do not discard the user's uncommitted benchmark/log activity.
2. **Wire research into the running app or correct the claim.** Add a research route and UI path, or honestly downgrade README/status to say research is library-only for now. This is the biggest functional gap.
3. **Fix documentation drift:** HSTS claim, Part 6 follow-up table contradictions, stale test counts/phase status, missing README companion/TLS/export sections. Keep Part 6 as the only ledger and tick/untick only after verified checks.
4. **Finish Phase 6B honestly:** either complete Figma artwork and real microphone proof, or keep the gate open and state the code-drawn avatar is the accepted prototype substitute.
5. **Finish Phase 12 deliberately:** PWA/offline shell, full small-screen patterns, threat-list update, and a real-phone check with HTTPS and revocable device token. Keep loopback default and allow-list rule.
6. **Then consider post-Phase-12 work:** scheduler, Gmail/Calendar through official APIs, vision, browser automation, coding sandbox. Skip Docker/Kubernetes and large local models.
7. **SentinelMind:** keep deferred behind Phase 12. Only S1 reading/planning can start as a light slice, with mock-only and public/synthetic data rules preserved.

---

## J. SKYLAR MASTER DEVELOPMENT CHECKPOINT

- **Master project:** SKYLAR MASTER DEVELOPMENT.
- **Current part:** 1 of 5.
- **Part 1 status:** Completed.
- **Current repository condition:** Branch `main` at `72edc70`, cleanly tracking `origin/main`, with uncommitted work: modified `idea/benchmarks/agent_eval_llama3.2_1b.json`, untracked `backend/logs/`, `backend/scripts/eval/memories.json`, `backend/scripts/eval_memory.py`, `backend/scripts/model_compare.py`, `idea/benchmarks/model_compare.json`. Preserved, not edited.
- **Existing functionality preserved:** Yes. Audit-only; no files changed, no commits, no resets, no deletions, no ledger edits.
- **Existing official implementation plan preserved:** Yes. `idea/part-06-implementation-plan.md` was not edited; no competing plan or ledger created.
- **Actual current development phase:** Phases 0–11 recorded complete with documented gaps; Phase 12 in progress (12.1–12.4 done, 12.5–12.8 open); Phase 8 runtime integration incomplete; prototype tagged `v0.1-prototype`.
- **Major verified achievements:** 726 backend tests collected and passing with 1 skip; mypy clean on 63 files; 51 Vitest tests pass; frontend build passes; 14 Playwright tests pass; security audits clean; voice, memory, RAG, agents, approvals, workspace guards, backup encryption and desktop companion implemented and tested.
- **Major unfinished tasks:** Fix lint/format failure from untracked scripts; wire research into API/UI (or correct docs); complete/record Phase 6B Figma and real-mic proof; Phase 12.5–12.8 and Gate 12; PostgreSQL verification; stale documentation updates.
- **Critical risks:** Prescribed four-check command currently fails; README falsely implies web research is usable; HSTS documented but absent; untracked benchmark shows live agent token-budget stop; plaintext database accepted risk; no OS sandbox for commands.
- **Important decisions requiring my approval:** How to handle untracked `eval_memory.py`/`model_compare.py` and modified benchmark; whether to wire research now or defer; whether to accept code-drawn avatar instead of Figma; whether to continue Phase 12 before any post-12 work.
- **Recommended next step:** Stabilise the working tree and documentation so `tasks.py check` passes, then approve the research wiring plan.
- **Is Part 2 ready to begin?** **Yes, after approval of this baseline.** The repository state is understood and verified; Part 2 can build on it without changing the official ledger during this audit.

---

## K. ChatGPT handover report

**Repository:** `https://github.com/Ppoloju/skylar`, branch `main`, latest commit `72edc70` ("Add per-device tokens with revoke and rate limit"). The repo is a monorepo with `backend/` (FastAPI + Python packages), `frontend/` (React + TypeScript), `idea/` (ten-part spec, Part 6 is the only ledger), `setup/`, and `modules/`. No files were changed in this audit.

**Condition:** A working local prototype, tagged `v0.1-prototype`. Core chat, local Ollama routing, voice, memory, document Q&A with citations, agents/task board/coordinator, approval-gated tools, audit log, encrypted backups, kill switch, device tokens, TLS config and responsive UI exist. The official ledger records Phases 0–11 complete with explicit gaps, hardening tasks 1–24 done, and Phase 12.1–12.4 done; Phase 12.5–12.8 and Gate 12 remain open. Phase 6B Figma art and real-microphone proof remain open.

**Verification evidence:**
- `uv run python scripts/tasks.py check` **failed at ruff** because untracked `backend/scripts/eval_memory.py` and `backend/scripts/model_compare.py` have 6 lint errors and 2 format failures. Because the runner short-circuits, mypy/pytest did not run in that command.
- `uv run pytest -q` passed with 1 skipped (726 tests collected; skip is the Windows symlink case).
- `uv run mypy` passed on 63 files.
- Frontend `npm test` passed: 12 files, 51 tests.
- Frontend `npm run build` passed.
- Playwright `npx playwright test` passed: 14 tests (desktop + phone).
- `tasks.py security` passed: pip-audit clean, npm audit 0 vulnerabilities.

**Main functional gap:** The research pipeline exists and is unit-tested, but the running app does not expose it. `main.py` imports only `PageFetcher`; there is no research API route and no research UI tab. README says web research works, which is not true in the running app.

**Documentation mismatches to fix later:** HSTS is claimed in Phase 11.5 but absent from `headers.py`; Part 6 follow-up table contradicts its own detailed avatar/egress checkboxes; `idea/README.md` and Part 5 progress table are stale (257 tests, Phase 8 "next"); README lacks the claimed Desktop companion section/command row and export/delete API rows; `ANTHROPIC_API_KEY` exists in settings but is unused.

**Uncommitted work to preserve:** modified `idea/benchmarks/agent_eval_llama3.2_1b.json` (live run now shows one task stopped at token budget), untracked `backend/logs/`, `backend/scripts/eval/memories.json`, `backend/scripts/eval_memory.py`, `backend/scripts/model_compare.py`, `idea/benchmarks/model_compare.json`.

**Security:** Strong local controls confirmed in code: token auth with constant-time compare, hashed revocable device tokens, loopback default with explicit remote allow-list, CORS allowlist, CSP/nosniff/frame/referrer/permissions headers, workspace path confinement, sensitive-file deny list, command allowlist with no shell and resolved executable path, untrusted-text fencing, prompt-injection corpus, taint guard, body/rate limits, encrypted AES-256-GCM backups, kill switch. Accepted limits: plaintext SQLite database, no OS sandbox for allowed commands, npm audit excludes dev tree, pip-audit skips local workspace packages, PostgreSQL/real-phone/real-mic not tested here.

**SentinelMind:** Specified only. `modules/sentinelmind/` has `module.yaml`, README files and `research.md`; no runnable code. It stays isolated, mock-only, with public/synthetic data only and no access to the core database. Do not start implementation before Phase 12; only S1 planning can be a light slice later.

**Hardware:** Use `setup/environment.md` numbers: i3-7100U, 16 GB RAM, Intel HD 620, no CUDA, Windows 11. Run one model at a time; `llama3.2:1b` is the practical chat default; 3B for slow one-shot; 7B batch only; no Docker/Kubernetes/large local models; training on free cloud GPUs.

**Next steps:** First clean the working tree/format the two untracked scripts and rerun the four checks. Then correct HSTS/docs and decide whether to wire research into API/UI now. Keep Part 6 as the only ledger and tick nothing without a passing check. Part 2 can start after this baseline is approved.
