# Technology, Licence and Resource Feasibility Plan

**Status:** Proposed technology, licensing, and ₹0/month resource plan (Part 4).

---

## 1. Technology Baseline & Interface Decisions

- **Primary Module Stack (Default):** Python `3.12` + `FastAPI` + `Pydantic v2` + `uv` + `pytest` + `ruff` + `mypy` (strict).
- **Local Storage First:** SQLite (`aiosqlite` / `sqlite3`) + JSONL + `NetworkX` (in-memory graphs). **Do NOT adopt Neo4j, Redis, Elasticsearch, MongoDB, Cassandra, dedicated vector DBs, Opik, or Langfuse as default dependencies** without measured benchmark need (`idea/part-07` Section 18.6 + Part 3 Branch E/G).
- **Existing Frontend:** React 19.3 + TypeScript 5.9 + Vite 8.3 served from central `skylar` on one origin (ADR-012).
- **Java Exception:** Java 21 + Spring Boot **only** inside `M14/sentinelmind/platform/` per existing SentinelMind spec.
- **Interface Policy:** Versioned HTTP v1 (`MODULE_API_STANDARD.md` + Wave 0 schemas) is **mandatory primary**. **MCP remains optional and off by default** (D9) unless a concrete tool-client need justifies explicit consent, validation, and no-token-passthrough controls.

---

## 2. Significant Dependency & Licence Register

| Dependency / Tool | Why Needed | Used By | Licence | Activity / Maintenance Snapshot (Part 3 @ 2026-12-16) | Resource Cost | Security Concerns | Alternatives | Mandatory / Optional | Status |
|---|---|---|---|---|---|---|---|---|---|
| **Python 3.12 / FastAPI / Pydantic / uv / pytest** | Core backend & module HTTP contract runtime | All modules (`E01–E11`, `M01–M17`) | PSF / MIT / MIT / MIT-Apache-2.0 / MIT | Actively maintained, already in `skylar` `backend/uv.lock` | Low (~50–120 MB RAM/process) | Pin via `uv.lock` + `pip-audit` | Flask / Litestar | **Mandatory** | **Existing in `skylar`; Proposed for modules (D7)** |
| **SQLAlchemy async + Alembic + aiosqlite** | Relational persistence & migrations | `E01, E04, E05, E10`, central `skylar` | MIT | Actively maintained, already in `skylar` | Low (SQLite ~0 idle RAM) | Parameterised queries only; no raw SQL API | Raw `sqlite3` (for small modules) | **Mandatory** (`skylar`/`E10`); **Optional** (small modules) | **Existing in `skylar`; Proposed for modules** |
| **React 19 / TypeScript / Vite** | Central single-origin web UI | Central `skylar` | MIT | Active, already in `frontend/package-lock.json` | Low runtime; ~4.8s build | OpenAPI drift check + `npm audit --omit=dev` | None needed | **Mandatory** (central UI) | **Approved/Existing** |
| **Ollama + `llama3.2:1b` (Q4) + `nomic-embed-text`** | Local private LLM & embeddings | `E03` (consumed by `E01/E02/E04/E05`) | Ollama MIT; Llama 3.2 Community (non-OSI); nomic Apache-2.0 | Active (`0.40.19` installed) | 1.3 GB + 274 MB; 1 model loaded at a time | Llama 3.2 use policy; local-only default | `FakeProvider` (tests), `llama.cpp` | **Optional** (tests use fake) | **Existing in `skylar`** |
| **faster-whisper (`tiny.en`)** | Local CPU speech-to-text | `E06` | MIT | Active (`1.2.1` in lock) | ~1.2s/clip on 2 threads | Audio treated as untrusted | FakeSTT (tests) | **Optional** | **Existing in `skylar`** |
| **Piper (`piper-tts` / `piper1-gpl`) + `en_US-lessac-medium`** | Fast CPU text-to-speech (`0.18` RTF) | `E06` (subprocess worker) | **GPL-3.0-or-later** (`piper-tts` 1.8.0); Lessac voice **research-only** | Active (`OHF-Voice/piper1-gpl`) | ~63 MB voice; 0.3–0.5s warm | **GPL boundary** requires separate process (ADR-013); Lessac cannot be bundled commercially | Kokoro-82M (Apache-2.0, slower 1.45s, still touches espeak-ng) | **Optional** | **Existing (`E06` subprocess)** |
| **Gitleaks** | Secret scanning pre-commit & CI | Central `skylar` + all module CIs | MIT | Active (`8.28.0` checksummed) | Negligible | Org GH Action needs licence key; use binary via `gitleaks.sh` | TruffleHog | **Mandatory** (CI/pre-commit) | **Existing in `skylar`** |
| **Trivy** | Optional SCA, container, IaC, SBOM, secret scan | `M14`, `M13`, `M12` | Apache-2.0 | Active (`aquasecurity/trivy`) | Single Go binary + DB cache | DB download needs network unless cached | `pip-audit`, OSV-Scanner | **Optional** | **Proposed** |
| **Semgrep CE** | Optional SAST static rules | `M14`, `M12`, `E09` | **LGPL-2.1** (CE); Pro is proprietary | Active | Moderate CPU | CE lacks cross-file taint; do not rely on proprietary features | Custom AST rules + Ruff | **Optional** | **Proposed** |
| **tree-sitter** | Multi-language deterministic AST parsing | `M12` (DevPilot) | MIT | Active | Very low CPU/RAM | Parse untrusted files only; zero code execution | Python `ast` (Python-only) | **Mandatory** (`M12` AST) | **Proposed (D4/D7)** |
| **NetworkX / NumPy / scikit-learn** | In-memory graphs, metrics, tabular ML demos | `M03` (NetworkX), `M01/M05/M06/M08/M09/M10/M17` | BSD-3 | Active | Low on synthetic demos | Pin versions; no untrusted pickle loading | Pure stdlib / SQLite | **Optional per module** | **Proposed (D7)** |
| **OpenCV (`opencv-python-headless`)** | Frame sampling & synthetic clip analysis | `M16` | Apache-2.0 | Active | Heavy CPU on large video; low on few frames | Video untrusted; strict size/frame limits | Pillow (images only, `M04`/`M06`) | **Mandatory** (`M16` only) | **Proposed (Wave 4)** |
| **Java 21 + Spring Boot + Maven** | SentinelMind platform-side defensive prototype | `M14/sentinelmind/platform/` | Apache-2.0 (Spring) | Active; Adoptium JDK 21 installed locally | **Heavy RAM (1–2 GB+ JVM)** | Mock-only; never run concurrently with Ollama/Python heavy model | None (required by SentinelMind spec) | **Optional** (`M14` SentinelMind only) | **Proposed (D3, post-Phase 12)** |
| **PyTorch / ONNX Runtime / SHAP / Phoenix** | Heavy ML / inference / XAI / optional trace UI | `M04, M05, M06, M07, M09, M02` | BSD / MIT / MIT / **ELv2** (Phoenix) | Active | Moderate–Heavy RAM; ONNX CPU-light | **Phoenix ELv2** restricts re-hosting; PyTorch too heavy for default CI | Fake encoders, permutation importance, SQLite trace viewer | **Optional extras only** | **Proposed (off by default)** |
| **AutoGen / LangGraph / CrewAI / Opik / Langfuse / Neo4j / FalkorDB** | Studied frameworks & servers | None (rejected as defaults) | Various (SSPLv1/AGPLv3 on FalkorDB; AutoGen archived) | AutoGen **archived** | Heavy RAM / multi-container | Licence & complexity contamination | Hand-written loops, SQLite | **Avoided / Rejected** | **Avoided by default** |

---

## 3. ₹0 Monthly Infrastructure & Hardware Feasibility Assessment

**Documented Hardware Baseline (`setup/environment.md`):** Windows 11 Home, Dell Vostro 14-3468, Intel Core i3-7100U (2 cores / 4 threads @ 2.40 GHz), 16 GB RAM (~6.66 GB free typical), Intel HD 620 (no CUDA/ROCm), ~700 GB free on `D:`, ~50 GB on `C:`.

### Workload Feasibility Matrix

| Workload | Feasibility on Laptop | ₹0 Execution Strategy & Fallback |
|---|---|---|
| **Local Python/React Dev & Tests** | **Feasible** (`pytest` 726 tests + `mypy` took 3m13s; `vitest` 51 tests took 2m08s; `vite build` 4.8s). | Run backend & frontend checks **sequentially** to avoid 2-core thrashing. |
| **Parallel Module Development** | **Feasible only across branches/tools, NOT concurrent heavy local execution.** | Develop in separate Git branches/repos; run **at most 1–2 lightweight module servers** locally alongside `skylar`. |
| **Local LLM Usage** | **1B comfortable (`12.1 tok/s`); 3B slow (`~48s` prefill/1k tok); 7B batch only; 13B+ impossible.** | Default CI/unit/demo tests to `FakeProvider`; `OLLAMA_MAX_LOADED_MODELS=1` on `D:\SkylarData\ollama`. |
| **Databases** | **SQLite ~0 MB RAM**; PostgreSQL optional via CI/Codespaces. | Never run Neo4j/Redis/ES/Mongo/Cassandra concurrently on laptop. Test Postgres in **GitHub Actions** or **Codespaces**. |
| **Voice & Multimedia (`E06`, `M04`)** | Whisper `tiny.en` + resident Piper ~2.5s end-to-end (`E06` feasible). | Fake STT/TTS & fake multimodal encoder in CI/default demos; tiny synthetic fixtures. |
| **Java / Spring Boot (`M14` SentinelMind)** | JDK 21 installed locally, `mvn` missing; running JVM + Python AI + Ollama exceeds 6.6 GB free RAM. | Keep SentinelMind off by default; build/test Java side in **GitHub Actions / Codespaces**; run at most 1 heavy service locally at a time. |
| **Video (`M16`), RL (`M10`), FL (`M05`)** | Toy/synthetic CPU demos (seconds–minutes) are feasible; real training/real-time video is **not feasible** locally. | **CPU toy synthetic fixtures locally**; optional **Kaggle Notebooks** (~30 GPU h/week, 2×T4, 12h session) or **Colab free** for public/synthetic training only. |
| **GitHub Actions & Codespaces** | ₹0 within free quotas (snapshot 2026-12-16: Actions ~$12/mo / ~2,000 private mins or free public; Codespaces 120 core-h/mo = ~60h on 2-core, 30-min idle stop). | **Verify quotas before heavy use.** Keep payment method off free accounts; cache `uv`/`npm`; stop Codespaces manually; never rely on AWS/GCP 6-month trials or always-on servers. |

---

## 4. Per-Wave Resource & Fallback Table

| Wave | CPU Need | Peak RAM Estimate | Storage (Outside Git) | GPU Need | Expected Local Exec Time (Demo/Tests) | Cloud Dependency | Cost Risk | Laptop Runnable? | Fallback if Constrained |
|---|---|---|---|---|---|---|---|---|---|
| **Roadmap A** | 2 cores (sequential) | 2–4 GB | Negligible | None | ~5–8 min full local check suite | Optional (`A8` Postgres on Actions/Codespaces) | **₹0** | **Yes** | Run Postgres check in GitHub Actions CI. |
| **Wave 0** | 1–2 cores | < 1 GB | < 50 MB | None | Seconds (schema/fixture checks) | None | **₹0** | **Yes** | N/A |
| **Wave 1A** (`M12 MVP`, `E03`, `E08`, `E11*`) | 2 cores | 1.5–3 GB (fake); ~5 GB w/ Ollama 1B | ~1.5 GB if Ollama 1B kept on D: | None | 10–60s fake demos; 1–3 min tests/module | GitHub Actions CI | **₹0** | **Yes** | Use fake providers if Ollama unavailable. |
| **Wave 1B** (`E06`, `M11`, `M02`, `M15`) | 2 cores | 1.5–3 GB (fake); ~3–4 GB w/ Whisper/Piper | ~200 MB voice models on D: | None | < 30s fake demos; ~1–2 min/module | GitHub Actions CI | **₹0** | **Yes** | Fake STT/TTS & fake LLM benchmarks. |
| **Wave 2** (`E04`, `E05`, `E01`, `E07`, `E02`) | 2 cores | 2–4 GB (`skylar` + 1–2 modules + 1B) | ~500 MB SQLite/models on D: | None | 2–5 min central + module regression | Actions CI (Postgres parity) | **₹0** | **Yes** (staged 1–2 modules live) | Run remaining modules in mock/in-process fallback mode behind flags. |
| **Wave 3** (`M01`, `M09`, `M03`, `E09p`, `E10p`, `M13`, `M14 base`) | 2 cores | 2–5 GB (one heavy/model at a time) | ~500 MB–2 GB | Optional (for `M01` quantisation exp) | Seconds–few min static/fixture; 10–30 min `M01` live 1B/3B batch | Optional Kaggle for `M01` larger evals | **₹0** | **Yes** (with single-heavy slot) | Recorded benchmark fixtures for `M01`; SQLite/NetworkX for `M03`. |
| **Wave 4** (`M04–M08`, `M10`, `M16`, `M17`, `SentinelMind`) | 2 cores (toy) | 3–6+ GB (SentinelMind JVM or `M16` video = heavy single slot) | 2–10 GB datasets on D: (outside Git) | **Cloud GPU recommended** (`M05`, `M10`, `M16`, `M17` training) | Seconds–2 min toy CPU demos; hours if real training | **Optional Kaggle/Colab** (public/synthetic only) + **Codespaces** (Java CI) | **₹0** (guarded by no-card/quota checks) | **Toy demos Yes; Real training/multi-cam No** | Keep heavy real modes off by default; CPU synthetic clip/grid-world always passes locally. |
