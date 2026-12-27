# Specialised module catalog (M01–M17)

Status: **partly implemented** (updated 2026-12-26). M12 exists as an independent repository (`modules/skylar-module-software-engineering/`, v0.1.0) and hosts the implemented read-only DevPilot MVP. M01–M11 and M13–M17 are proposed; none of those 16 exists yet. Each module gets an independent GitHub repository and must run without the central SKYLAR repository.

Technology default: Python 3.12 + FastAPI + Pydantic + `uv`, unless a module has a clear reason for another stack. All use the common HTTP contract. Demo data is synthetic or small and public. Model weights and large datasets stay out of Git.

SentinelMind is **not** a separate module. It is a mock-only research subproject inside M14.

---

## M01 — Hardware-Aware AI Model Optimisation and Token Economy
- **Repository:** `skylar-module-llm-optimisation`
- **Purpose:** Reduce model cost, memory and token use on constrained hardware.
- **Features:** Quantisation and model-format experiments; CPU/GPU-aware model selection; memory and inference profiling; tokenisation efficiency; prompt/context compression; input/output token cost analysis; resource- and cost-constrained routing recommendations; benchmark experiments.
- **Technology:** Python; ONNX Runtime/llama.cpp adapters optional; CPU baseline; benchmark reports in JSON/Markdown.
- **API boundary:** `optimise.recommend`, `benchmark.run`, `token.analyse`, `compress.context`.
- **Dependencies:** E03 model runtime; E08 evaluation runner optional; M11 for benchmark datasets; cloud GPU only optional.
- **Hardware:** Moderate CPU; optional GPU; cloud GPU recommended for large-model quantisation experiments.
- **Standalone:** CLI plus local API; synthetic prompts and a tiny local model or recorded measurements; demo mode uses static benchmark fixtures.
- **Tests:** Routing-policy constraints, token accounting, compression round trip, deterministic benchmark fixture, no cloud calls by default.
- **Complexity:** Medium–High.

## M02 — AI Agent Evaluation and Observability
- **Repository:** `skylar-module-agent-evaluation`
- **Purpose:** Measure and explain agent reliability, tool use, cost and latency.
- **Features:** Task-completion scoring; tool-use accuracy; multi-step traces; failure classification; latency/cost monitoring; regression suites; multi-agent evaluation; trace export.
- **Technology:** Python; OpenTelemetry-compatible trace model optional; JSONL/SQLite trace store.
- **API boundary:** `trace.ingest`, `evaluation.run`, `report.compare`, `failure.analyse`.
- **Dependencies:** E02 run records and E08 harness; M11 optional for model comparisons.
- **Hardware:** Lightweight CPU.
- **Standalone:** Replay synthetic agent traces; demo report with fixed examples.
- **Tests:** Trace schema, metric calculations, regression threshold, redaction, deterministic replay.
- **Complexity:** Medium.
- **Overlap rule:** E08 owns SKYLAR's built-in evaluation runner and regression suites. M02 owns specialised agent trace analysis, reliability metrics and multi-agent experiments. M02 may consume E08 output; E08 does not duplicate M02 features.

## M03 — Adaptive Memory and GraphRAG Intelligence
- **Repository:** `skylar-module-adaptive-memory`
- **Purpose:** Add graph-structured, adaptive long-term memory and retrieval.
- **Features:** Entity/relation extraction; knowledge graph storage; graph retrieval; temporal memory; consolidation/forgetting policies; retrieval-quality evaluation; graph reasoning.
- **Technology:** Python; SQLite graph prototype first; NetworkX optional; Neo4j only as an optional adapter.
- **API boundary:** `graph.ingest`, `graph.query`, `memory.consolidate`, `retrieval.evaluate`.
- **Dependencies:** E04 memory records and E05 document chunks via contracts; E03 embedding runtime; no direct central DB.
- **Hardware:** Moderate CPU for small graphs; optional GPU for embedding extraction.
- **Standalone:** In-memory/SQLite sample graph with synthetic notes.
- **Tests:** Entity extraction fixtures, temporal queries, consolidation idempotence, retrieval evaluation, graph cycle safety.
- **Complexity:** High.
- **Overlap rule:** E04 remains canonical long-term memory owner. M03 produces graph indexes and adaptive retrieval experiments; it does not replace E04 storage.

## M04 — Multimodal AI and Cross-Modal Retrieval
- **Repository:** `skylar-module-multimodal`
- **Purpose:** Understand and retrieve across text, image and audio.
- **Features:** Multimodal embeddings; cross-modal search; image/document understanding; unified representations; cross-modality evaluation.
- **Technology:** Python; small ONNX or CPU-compatible models for demo; optional GPU for larger encoders.
- **API boundary:** `embed.multimodal`, `search.crossmodal`, `understand.image`, `evaluation.run`.
- **Dependencies:** E03/E05 optional; M03 optional graph index.
- **Hardware:** Moderate CPU demo; optional GPU; heavy CPU for large batches.
- **Standalone:** Tiny synthetic image/text/audio fixtures; demo search across a small sample set.
- **Tests:** Modality adapters, embedding shape, ranking fixture, missing-modality handling, no model downloads in CI.
- **Complexity:** Medium–High.

## M05 — Privacy-Preserving Federated Learning
- **Repository:** `skylar-module-federated-learning`
- **Purpose:** Research federated training and privacy-preserving model updates.
- **Features:** Federated training simulations; non-IID data splits; differential privacy experiments; secure aggregation research; federated evaluation.
- **Technology:** Python; small scikit-learn or PyTorch models; simulates clients on one machine.
- **API boundary:** `experiment.start`, `experiment.status`, `evaluation.report`.
- **Dependencies:** None at runtime; M08 optional experiment tracking.
- **Hardware:** Lightweight CPU demo; cloud GPU recommended for real training.
- **Standalone:** Synthetic tabular dataset and two to five simulated clients.
- **Tests:** Aggregation correctness, non-IID split, privacy-budget accounting, reproducibility seed, no false claim of formal privacy.
- **Complexity:** High.
- **Safety rule:** Research prototype only. Do not claim production privacy without formal evaluation.

## M06 — Industrial Anomaly Detection and Defect Intelligence
- **Repository:** `skylar-module-industrial-anomaly`
- **Purpose:** Detect and explain anomalies in industrial sensor and image data.
- **Features:** Sensor/time-series anomaly detection; visual defect detection; predictive maintenance; fault classification; anomaly explanations; benchmark datasets.
- **Technology:** Python; scikit-learn/statsmodels; small vision model optional.
- **API boundary:** `detect.timeseries`, `detect.image`, `classify.fault`, `explain.anomaly`, `benchmark.run`.
- **Dependencies:** None core; M09 optional explanations; M08 optional tracking.
- **Hardware:** Moderate CPU on small datasets; optional GPU for vision; heavy CPU for long sensor histories.
- **Standalone:** Synthetic sensor series and tiny public defect images.
- **Tests:** Anomaly scoring, threshold handling, missing sensor values, deterministic fixtures, explanation shape.
- **Complexity:** Medium–High.

## M07 — Multilingual NLP and Indian Language Intelligence
- **Repository:** `skylar-module-multilingual-nlp`
- **Purpose:** Process Indian languages and code-mixed text/speech.
- **Features:** Language identification; translation adapters; multilingual embeddings; code-mixing handling; text/speech interfaces; regional-language evaluation.
- **Technology:** Python; CPU-compatible open models for demo; optional GPU; no paid translation API as default.
- **API boundary:** `language.detect`, `translate`, `embed.multilingual`, `evaluate`.
- **Dependencies:** E03 optional; E06 optional voice interface; M04 optional multimodal.
- **Hardware:** Moderate CPU demo; optional GPU for larger models.
- **Standalone:** Small synthetic phrase sets and a lightweight demo language-ID model.
- **Tests:** Language-ID fixture, transliteration/code-mix cases, translation adapter contract, missing-model fallback.
- **Complexity:** High.

## M08 — Automated ML and MLOps Intelligence
- **Repository:** `skylar-module-mlops`
- **Purpose:** Manage reproducible ML workflows, experiments and model lifecycle.
- **Features:** Experiment tracking; training pipelines; model versioning; deployment manifests; drift detection; reproducibility checks; model monitoring; ML CI/CD definitions.
- **Technology:** Python; local file/SQLite experiment store; MLflow-compatible adapter optional; no mandatory hosted service.
- **API boundary:** `experiment.log`, `pipeline.run`, `model.register`, `drift.check`, `monitor.report`.
- **Dependencies:** Optional M05/M06/M10 training jobs; optional cloud storage.
- **Hardware:** Lightweight CPU for tracking; moderate CPU for small pipelines; cloud GPU recommended for training.
- **Standalone:** Local experiment store and a tiny training demo.
- **Tests:** Reproducibility seed, artifact hash, model version transition, drift fixture, pipeline failure handling.
- **Complexity:** Medium–High.

## M09 — Explainable and Trustworthy AI
- **Repository:** `skylar-module-explainable-ai`
- **Purpose:** Explain model decisions and measure trust properties.
- **Features:** Feature attribution; model interpretability; bias/fairness evaluation; uncertainty estimation; explanation quality evaluation; human-review report.
- **Technology:** Python; scikit-learn/SHAP-style adapters optional; CPU-first.
- **API boundary:** `explain.prediction`, `fairness.evaluate`, `uncertainty.estimate`, `review.create`.
- **Dependencies:** Optional M06/M17 models through adapters; E09 audit for review records optional.
- **Hardware:** Lightweight to moderate CPU; optional GPU for large model explanations.
- **Standalone:** Synthetic tabular classifier and explanation report.
- **Tests:** Attribution shape and determinism, fairness metric fixture, uncertainty bounds, model-agnostic adapter.
- **Complexity:** Medium.

## M10 — Reinforcement Learning Decision Intelligence
- **Repository:** `skylar-module-rl-decision`
- **Purpose:** Train and evaluate RL policies in simulated environments.
- **Features:** RL algorithms; environment simulation; reward design; policy evaluation; safe exploration experiments; training/evaluation pipelines.
- **Technology:** Python; Gymnasium-compatible tiny environments; stable-baselines-style algorithms optional.
- **API boundary:** `environment.register`, `train.start`, `policy.evaluate`, `experiment.status`.
- **Dependencies:** Optional M08 tracking and M09 explanation.
- **Hardware:** Lightweight CPU for toy environments; moderate CPU for small runs; cloud GPU recommended for larger training.
- **Standalone:** Built-in toy environment or synthetic grid world.
- **Tests:** Deterministic seed, policy improvement fixture, safety constraint, checkpoint round trip.
- **Complexity:** Medium–High.

## M11 — LLM Benchmarking and Prompt Evaluation
- **Repository:** `skylar-module-llm-benchmarking`
- **Purpose:** Reproducibly compare prompts and models on quality, latency and tokens.
- **Features:** Zero-shot/few-shot tests; role and structured prompts; reasoning-quality scoring; answer correctness; latency/token measurement; model comparison; versioned benchmark datasets.
- **Technology:** Python; provider adapters; JSON/CSV result format; small public/synthetic datasets.
- **API boundary:** `benchmark.run`, `prompt.evaluate`, `model.compare`, `dataset.list`.
- **Dependencies:** E03 or an OpenAI-compatible adapter; E08 runner optional; M01 optional optimisation findings.
- **Hardware:** Lightweight CPU; external service required only when comparing a hosted model; local Ollama optional.
- **Standalone:** Fake deterministic model plus bundled tiny fixture dataset.
- **Tests:** Scoring determinism, dataset version pinning, latency/token accounting, provider error handling, no key leakage.
- **Complexity:** Medium.

## M12 — Software Engineering Intelligence
- **Repository:** `skylar-module-software-engineering` — **exists** (`Ppoloju/skylar-module-software-engineering`, local clone `modules/skylar-module-software-engineering/`, v0.1.0, contract v1.0.0).
- **Purpose:** Assist repository understanding, review and maintenance. The implemented read-only subsystem is named **DevPilot**.
- **Features implemented (DevPilot MVP):** static repository scans (Python AST; token-based JavaScript/TypeScript; basic symbols for Go, Rust, Java, C#, Ruby and PHP), Git facts, dependency and config checks, shell/container checks, offline dependency advisories, high-entropy secret redaction, `.devpilotignore` and baseline suppressions; JSON, Markdown and SARIF reports; scan compare; `repo.next` task suggestions; session analysis; static `contract.check` readiness checklist; optional adapters for installed ruff, mypy, gitleaks, semgrep, trivy and opt-in pytest.
- **Technology:** Python 3.12, FastAPI, Pydantic, uv; static mode needs no LLM and makes no outbound calls.
- **API boundary implemented:** `repo.scan` (async/stream, idempotency), `repo.report`, `repo.compare`, `session.analyse`, `repo.next`, `contract.check`.
- **Dependencies:** E03 optional for LLM assistance (not required by the MVP); E11 optional for external docs (off by default).
- **Hardware:** Lightweight CPU for static analysis.
- **Standalone:** Works without central SKYLAR in static mode; demo and CI scan scripts exist.
- **Tests:** Module suite covers scanner rules, report formats, safety, auth/egress, state encryption, hardening, contract kit and follow-ups. Central adapter and stream tests cover the integrated route.
- **Limits:** Read-only by default; no repository code execution unless optional pytest adapter is explicitly enabled; no full JS/TS AST; Go/Rust/Java/C#/Ruby/PHP get basic symbol extraction only; `contract.check` is a file checklist, not a live handshake.
- **Status:** **IMPLEMENTED** as an independent module with thin central adapter. It is not registered in a live `config/modules.yaml` and is not a Git submodule.

## M13 — Cloud and DevOps Intelligence
- **Repository:** `skylar-module-cloud-devops`
- **Purpose:** Analyse infrastructure, deployments and CI/CD with permission controls.
- **Features:** IaC analysis; deployment and configuration checks; CI/CD assistance; container security checks; monitoring summaries; cost-optimisation suggestions.
- **Technology:** Python; static analysis first; optional adapters for Trivy/Checkov-style tools if installed; no mandatory cloud SDK.
- **API boundary:** `iac.analyse`, `container.scan`, `config.review`, `cost.analyse`, `deployment.plan`.
- **Dependencies:** Optional M14 for vulnerability/compliance mapping.
- **Hardware:** Lightweight CPU; external service required only for live cloud inspection, which is disabled by default.
- **Standalone:** Synthetic Terraform-like files, Dockerfile and CI YAML fixtures.
- **Tests:** IaC fixture rules, secret redaction, no network by default, container scan adapter failure, permission gate for actions.
- **Complexity:** Medium–High.
- **Safety rule:** Read-only analysis by default. Any change or deployment is a proposed plan that needs explicit human approval outside the module.

## M14 — Intelligent Vulnerability Assessment and Security Compliance
- **Repository:** `skylar-module-security-compliance`
- **Purpose:** Defensive vulnerability assessment, dependency security and compliance mapping.
- **Features:** SCA; dependency and configuration checks; compliance mapping; risk prioritisation; security reports; defensive threat intelligence; SentinelMind research subproject.
- **Technology:** Python API; optional local scanner adapters; SentinelMind keeps its Python AI + Java Spring Boot design inside `sentinelmind/`.
- **API boundary:** `vulnerability.scan`, `compliance.map`, `risk.prioritise`, `report.create`; SentinelMind tools remain mock-only.
- **Dependencies:** Optional E09 audit; E11 optional for public advisory fetch with allow-list; no direct vault access.
- **Hardware:** Lightweight CPU for scanning; SentinelMind platform is a heavy workload (JVM + Python) and starts on demand.
- **Standalone:** Synthetic vulnerable dependency manifest and sample SBOM; SentinelMind mock-only demo.
- **Tests:** Scanner adapter contract, risk scoring, SBOM parsing, compliance map, mock-only SentinelMind guard, no live exploitation.
- **Complexity:** Medium–High.
- **SentinelMind boundary:** Preserve its spec, source-of-truth rules, mock-only mode, public/synthetic data rule and its own data folder. It is not an 18th module. A separate `skylar-module-sentinelmind` repository is not proposed now.

## M15 — AI Agent Security Testing and Protection Framework
- **Repository:** `skylar-module-agent-security`
- **Purpose:** Test agent security boundaries and validate defensive controls in authorised environments.
- **Features:** Threat models; prompt-injection test suites; tool-abuse and permission-boundary tests; controlled data-exfiltration simulations; policy validation; red-team scenarios; defensive countermeasure checks.
- **Technology:** Python; local mock agents/tools; test fixtures; no real exploit payloads.
- **API boundary:** `scenario.list`, `scenario.run`, `policy.validate`, `report.create`.
- **Dependencies:** E07 permission model contract; E02 optional trace format; E09 audit optional; M02 optional result analysis.
- **Hardware:** Lightweight CPU.
- **Standalone:** Mock agent and mock tools with synthetic secrets marked as fake.
- **Tests:** Injection corpus, permission bypass attempts blocked, policy expectation checks, scope guard, no real credentials or destructive actions.
- **Complexity:** Medium.
- **Safety rule:** Controlled, authorised, synthetic environments only. Do not implement credential theft, unauthorised exploitation or destructive attack automation.

## M16 — Multi-Environment Intelligent Video Analytics and Event Intelligence
- **Repository:** `skylar-module-video-intelligence`
- **Purpose:** Detect and summarise events across video sources and environments.
- **Features:** Object/event detection; temporal event analysis; multi-camera correlation; environment-specific model adapters; video retrieval; event summarisation; cross-environment evaluation.
- **Technology:** Python; OpenCV; small CPU-compatible detector for demo; optional GPU; sample synthetic clips.
- **API boundary:** `video.analyse`, `event.query`, `camera.register`, `evaluation.run`.
- **Dependencies:** M04 optional multimodal embeddings; M08 optional experiment tracking.
- **Hardware:** Heavy CPU or optional GPU; cloud GPU recommended for multi-camera or real-time work.
- **Standalone:** Synthetic clip and single-camera mode; CPU demo processes a few frames, not real-time.
- **Tests:** Frame sampling, event timeline, camera isolation, missing-footage handling, retention/privacy guard.
- **Complexity:** High.
- **Privacy rule:** Process local video only; no cloud upload without explicit config; face/identity features are out of scope unless separately approved.

## M17 — LLM-Augmented Reinforcement Learning for Product Recommendation
- **Repository:** `skylar-module-recommendation-rl`
- **Purpose:** Research conversational recommendation with feedback-based ranking.
- **Features:** Preference modelling; conversational recommendations; feedback-based ranking; explainable recommendations; offline policy evaluation; recommendation benchmarks.
- **Technology:** Python; synthetic product catalog; bandit/RL simulation; optional local LLM adapter via E03-style interface.
- **API boundary:** `recommend.next`, `feedback.record`, `policy.evaluate`, `explanation.get`.
- **Dependencies:** Optional M10 RL algorithms; optional M09 explanations; external LLM only if configured.
- **Hardware:** Lightweight to moderate CPU; cloud GPU recommended for LLM fine-tuning research.
- **Standalone:** Synthetic catalog and simulated user feedback; deterministic demo.
- **Tests:** Feedback logging, offline policy evaluation, cold-start handling, explanation shape, reproducibility seed.
- **Complexity:** Medium–High.
- **Evidence rule:** Do not claim improved recommendation performance without a reproducible experiment and reported baseline.

---

## Module count

| Group | Count |
|---|---:|
| Existing modules E01–E11 | 11 |
| New specialised modules M01–M17 | 17 |
| **Module repositories** | **28** |
| Central SKYLAR repository | 1 |
| **Total repositories proposed** | **29** |

SentinelMind is inside M14, so it adds no repository to this count.
