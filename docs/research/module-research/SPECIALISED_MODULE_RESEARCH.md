# Specialised module research profiles (M01–M17)

Status: **proposed**. None of these modules exists yet. Each profile uses the 21 fields in [README.md](README.md). Estimates are rough focus-days (2–3 hours each), not ledger status. SentinelMind is inside M14, not a separate module. Research access date: 2026-12-16.

---

## M01 — `skylar-module-llm-optimisation`

1. **Module ID and exact repository:** M01 — `skylar-module-llm-optimisation`.
2. **Status:** Proposed; no repository or code exists.
3. **Purpose and scope:** Measure and reduce model cost, memory and token use on constrained hardware; produce reproducible optimisation recommendations. Does not replace E03 runtime routing.
4. **Features:** Quantisation/model-format experiments; CPU/GPU-aware model selection; memory/inference profiling; tokenisation efficiency and token ledger; prompt/context compression; input/output cost analysis; routing recommendations; benchmark reports.
5. **Internal components:** Token-ledger instrument, benchmark runner, fixture provider, quantisation/runtime adapter (optional), compression experiment arm, routing evaluator, report/statistics generator.
6. **Recommended architecture:** CLI + local FastAPI service; deterministic fake/recorded measurements by default; optional local model adapters; JSON/Markdown reports; recommendations only; E03 applies approved policy.
7. **Recommended technology stack:** Python 3.12, FastAPI, Pydantic, `uv`, pytest; NumPy/SciPy for metrics/statistics; optional llama.cpp/ONNX Runtime adapter as extra, not default.
8. **Suitable open-source references:** OpenJarvis resource/latency metrics; lm-evaluation-harness/OLMES evaluation discipline; SKYLAR existing `prompt_curve`, `token_bench`; Part 3 `llm-optimisation/README.md`.
9. **Reusable tools and libraries:** Existing SKYLAR benchmark fixtures/scripts if licence allows; pytest; JSON schema; optional llama.cpp/ORT only when installed.
10. **Dependencies:** E03 adapter for routing recommendations; optional E08 regression runner and M11 datasets. Never owns provider runtime.
11. **Data ownership:** Benchmark measurements, token ledgers, compression profiles, resource/cost recommendations. No model weights, private prompts or production routing state.
12. **API contract requirements:** `optimise.recommend`, `benchmark.run`, `token.analyse`, `compress.context`; async benchmark run; progress/status/cancel; report retrieval; per-segment token and latency fields.
13. **Security boundaries:** No network/cloud by default; public/synthetic prompts only; untrusted prompt text treated as data; compression must not bypass safety/instructions; local model downloads explicit/checksum; GPU/cloud opt-in only.
14. **Testing strategy:** Routing constraints, token accounting, compression round-trip and no-loss checks on numbers/instructions, deterministic fake benchmark, report schema, confidence intervals, no cloud default, contract/standalone tests.
15. **CPU-only demonstration strategy:** Fake/recorded provider with 10–20 synthetic prompts; token-ledger and report demo runs in seconds.
16. **Optional GPU/cloud strategy:** Optional local llama.cpp/Ollama; GPU optional; cloud GPU useful only for large quantisation/benchmark experiments with public/synthetic data and explicit opt-in.
17. **Estimated development complexity:** Medium–High.
18. **Estimated development time:** 10–15 focus-days (~2–3 weeks).
19. **Major risks:** Noisy judge/benchmarks; compression ROI may be negative; small-model quantisation loss; scope creep into E03; cherry-picked results.
20. **Acceptance criteria:** Token ledger and baseline report work; A0–A6 experiment plan supported; reports include CIs, seeds, model/config pins and judge calibration; no non-inferiority violation hidden; no cloud default; standalone/contract tests pass.
21. **Integration readiness criteria:** E03/E08/M11 interfaces pinned; recommendations require explicit policy approval; E08 regression passes for any recommended default; Stage C passed; no runtime dependency unless approved.

---

## M02 — `skylar-module-agent-evaluation`

1. **Module ID and exact repository:** M02 — `skylar-module-agent-evaluation`.
2. **Status:** Proposed; no repository or code exists.
3. **Purpose and scope:** Measure and explain agent reliability, tool use, cost and latency from traces. Not SKYLAR's built-in regression runner (E08) or public LLM benchmarks (M11).
4. **Features:** Task-completion scoring; tool-use accuracy; multi-step trace analysis; failure classification; latency/cost metrics; regression suites; multi-agent evaluation; trace export.
5. **Internal components:** Trace schema/ingest, deterministic replay, metric calculators, failure classifier, regression comparator, redaction, report exporter, optional Phoenix/OTel adapter.
6. **Recommended architecture:** Standalone local service with SQLite/JSONL trace store; OTel-compatible span schema; synthetic trace replay; optional local Phoenix UI adapter; no runtime dependency on E02.
7. **Recommended technology stack:** Python 3.12, FastAPI, Pydantic, SQLite/JSONL, `uv`, pytest. Optional OTel export and Phoenix adapter (ELv2 review).
8. **Suitable open-source references:** OpenJarvis traces/resource metrics; OpenAI Agents SDK trace tree; OTel GenAI conventions; Phoenix (single container, SQLite); Opik/Langfuse study only.
9. **Reusable tools and libraries:** pytest, SQLite, JSONL, Pydantic; optional OpenTelemetry SDK/Phoenix; no heavy observability stack in default install.
10. **Dependencies:** Optional E02 trace input, E08 harness, M11 comparisons, E09 audit/redaction rules. No required runtime dependency.
11. **Data ownership:** Agent traces, reliability metrics, failure reports, regression baselines. No private payloads by default; no central DB.
12. **API contract requirements:** `trace.ingest`, `evaluation.run`, `report.compare`, `failure.analyse`; async for batch analysis; trace export; schema/version fields; pagination/limits.
13. **Security boundaries:** Redact prompts/secrets/private data by default; configurable retention; local-only; no central DB/vault; no network default; evidence comes from deterministic logs, not LLM root-cause claims.
14. **Testing strategy:** Trace schema validation, metric fixture, regression threshold, redaction, deterministic replay, malformed trace, multi-agent trace, retention/delete, contract/standalone tests.
15. **CPU-only demonstration strategy:** Bundled synthetic agent traces with known failures; replay/report runs offline without a model.
16. **Optional GPU/cloud strategy:** None required; no cloud upload by default. Optional local LLM explanation is not needed for core.
17. **Estimated development complexity:** Medium.
18. **Estimated development time:** 8–12 focus-days (~1.5–2 weeks).
19. **Major risks:** Overlap with E08/M11; weak failure attribution; trace PII leakage; metric gaming; UI/tool bloat.
20. **Acceptance criteria:** Synthetic trace replay works; metrics/regression/redaction tests pass; trace export schema valid; no private content in default output; contract/standalone tests pass.
21. **Integration readiness criteria:** E02 trace schema shared and pinned; E08/M11 boundary documented; central adapter/audit/retention tested; Stage C passed; Phoenix optional behind config.

---

## M03 — `skylar-module-adaptive-memory`

1. **Module ID and exact repository:** M03 — `skylar-module-adaptive-memory`.
2. **Status:** Proposed; no repository or code exists.
3. **Purpose and scope:** Add graph-structured, temporal and adaptive memory/retrieval indexes without replacing E04 canonical memory or E05 documents.
4. **Features:** Entity/relation extraction; graph storage; graph retrieval; temporal memory with valid/observed time; consolidation/forgetting policy; retrieval-quality evaluation; graph reasoning experiments.
5. **Internal components:** Graph schema/store port, extractor (rule/fake/optional LLM), provenance linker, temporal query, consolidation job, retrieval evaluator, optional graph backend adapter.
6. **Recommended architecture:** SQLite/NetworkX-style prototype first; derived graph links to E04/E05 source IDs; append raw evidence; no graph server default; optional Neo4j/FalkorDB adapter later only.
7. **Recommended technology stack:** Python 3.12, FastAPI, Pydantic, SQLite, optional NetworkX, `uv`, pytest. Optional graph-server adapter as extra.
8. **Suitable open-source references:** Graphiti (bi-temporal pattern); Hindsight (memory-bank/write-time enrichment); LightRAG/Cognee (study); GraphRAG papers (narrow wins); Mem0 study only (OSS graph limits).
9. **Reusable tools and libraries:** SQLite, optional NetworkX, pytest, JSON schema; E04/E05 APIs. No required LLM or graph server.
10. **Dependencies:** E04 record adapter required; E05 optional; E03 optional embeddings; M04 optional multimodal index.
11. **Data ownership:** Entity/relation graph, edge provenance/validity, consolidation state, graph retrieval indexes. Not canonical memory rows or document chunks.
12. **API contract requirements:** `graph.ingest`, `graph.query`, `memory.consolidate`, `retrieval.evaluate`; async for ingestion/consolidation; source IDs, validity timestamps, provenance and scores in results.
13. **Security boundaries:** Scope checks through source records; untrusted text quarantined; no central DB/other module DB; provenance mandatory; graph server off by default; no raw embeddings in response; delete/export derived data.
14. **Testing strategy:** Entity/relation extraction fixtures, temporal queries, conflict/supersession, consolidation idempotence, cycle safety, retrieval evaluation vs baseline, scope isolation, contract/standalone tests.
15. **CPU-only demonstration strategy:** Synthetic notes + SQLite/NetworkX graph demo; no model download, no server.
16. **Optional GPU/cloud strategy:** Optional local embedding/extraction model; GPU optional. Optional graph server adapter later; cloud not default and no private data.
17. **Estimated development complexity:** High.
18. **Estimated development time:** 15–22 focus-days (~3–4 weeks).
19. **Major risks:** GraphRAG overclaim; extraction errors/poisoning; ops burden of graph server; duplicate memory store; temporal conflict bugs.
20. **Acceptance criteria:** Fixtures pass; retrieval gain demonstrated only on target query classes; provenance complete; consolidation idempotent; no central DB; CPU demo and contract tests pass.
21. **Integration readiness criteria:** E04/E05 contracts pinned; derived data export/delete; retrieval regression reported; graph backend optional/off by default; Stage C passed.

---

## M04 — `skylar-module-multimodal`

1. **Module ID and exact repository:** M04 — `skylar-module-multimodal`.
2. **Status:** Proposed; no repository or code exists.
3. **Purpose and scope:** Multimodal embeddings, cross-modal search and image/document understanding. Adds capabilities without replacing E05 document/citation ownership.
4. **Features:** Multimodal embeddings; cross-modal retrieval; image/document understanding; unified representation; cross-modality evaluation.
5. **Internal components:** Modality encoder ports (image/text/audio), deterministic fake encoder, embedding index, cross-modal search, evaluation fixtures, optional ONNX adapter.
6. **Recommended architecture:** Standalone FastAPI; CPU demo with tiny synthetic image/text/audio fixtures and fake encoder; optional small CPU encoder; E05 keeps citations; M03 optional graph index.
7. **Recommended technology stack:** Python 3.12, FastAPI, Pydantic, SQLite/JSON, `uv`, pytest. Optional Pillow and ONNX Runtime with approved small models; no mandatory PyTorch.
8. **Suitable open-source references:** Existing SKYLAR E05 retrieval and M03 graph design; OpenJarvis retrieval abstractions (study). No specific multimodal model is bundled; verify model licence/size before adoption.
9. **Reusable tools and libraries:** SQLite, pytest, Pydantic; optional Pillow/ONNX. Deterministic fake encoder for CI.
10. **Dependencies:** Optional E03 embeddings, E05 document IDs/citations, M03 graph index. No required core dependency for demo.
11. **Data ownership:** Multimodal embeddings, cross-modal index, evaluation sets. Not canonical documents, citations, memories or raw private media.
12. **API contract requirements:** `embed.multimodal`, `search.crossmodal`, `understand.image`, `evaluation.run`; content-type/size limits; async batch; provenance/source IDs/scores; cancel.
13. **Security boundaries:** Media is untrusted; type/size limits; no cloud upload default; no face/identity features unless separately approved; no raw media in logs; no central DB; derived index export/delete.
14. **Testing strategy:** Modality adapters, embedding shape, ranking fixture, missing modality error, no model download in CI, upload limits, provenance, contract/standalone tests.
15. **CPU-only demonstration strategy:** Tiny synthetic image/text/audio fixtures + deterministic fake encoder; search demo offline.
16. **Optional GPU/cloud strategy:** Small CPU ONNX encoder optional; GPU for larger encoders/batches; cloud GPU only explicit/public-synthetic, not default.
17. **Estimated development complexity:** Medium–High.
18. **Estimated development time:** 12–18 focus-days (~2–3 weeks).
19. **Major risks:** Model size/licence; CPU slowness; weak evaluation; media privacy; replacing E05 citations by accident.
20. **Acceptance criteria:** Offline CPU demo and ranking fixture pass; missing modality handled; E05 citation ownership preserved; no model download in CI; contract/standalone tests pass.
21. **Integration readiness criteria:** E05/M03 adapters pinned; explicit model opt-in and licence assessment; privacy review; derived-data delete/export; Stage C passed.

---

## M05 — `skylar-module-federated-learning`

1. **Module ID and exact repository:** M05 — `skylar-module-federated-learning`.
2. **Status:** Proposed research prototype; no repository or code exists.
3. **Purpose and scope:** Simulate federated training and privacy-preserving updates for research. Not a production privacy or distributed training platform.
4. **Features:** Federated training simulation; non-IID client splits; differential-privacy experiments; secure-aggregation research; federated evaluation.
5. **Internal components:** Client simulator, partition generator, aggregation logic, privacy-budget accounting, experiment runner, evaluation report, seed/config manager.
6. **Recommended architecture:** Standalone local CPU simulation with 2–5 synthetic clients and a small model; no real network; optional M08 tracking; research limitations clearly reported.
7. **Recommended technology stack:** Python 3.12, FastAPI, Pydantic, NumPy/scikit-learn, `uv`, pytest. Optional PyTorch only for larger GPU experiments; no mandatory distributed framework.
8. **Suitable open-source references:** No repository in the Part 3 reference library directly covers federated learning. Evaluate Flower/Opacus/OpenFL separately with licence/security review; none is adopted here.
9. **Reusable tools and libraries:** NumPy/scikit-learn, pytest, JSON reports; optional M08 adapter.
10. **Dependencies:** None at runtime for demo; optional M08 experiment tracking. No private client data.
11. **Data ownership:** Simulated client partitions, experiment configs, privacy-budget records, evaluation reports. No real user data.
12. **API contract requirements:** `experiment.start`, `experiment.status`, `evaluation.report`; async with cancel; seed/config/version in results; resource limits.
13. **Security boundaries:** Synthetic/public data only; no network between real clients; no credentials/central DB; no claim of formal privacy without proof; DP accounting must be explicit and limitations visible.
14. **Testing strategy:** Aggregation correctness, non-IID split, privacy-budget accounting, seed reproducibility, no formal-privacy overclaim, malformed config, contract/standalone tests.
15. **CPU-only demonstration strategy:** Tiny synthetic tabular dataset + 2–5 simulated clients; runs in seconds/minutes on CPU.
16. **Optional GPU/cloud strategy:** Cloud GPU recommended for realistic training; public/synthetic only; CPU demo remains required.
17. **Estimated development complexity:** High (research).
18. **Estimated development time:** 10–15 focus-days (~2–3 weeks) for a bounded research demo.
19. **Major risks:** False privacy/security claims; numerical/aggregation bugs; scope creep; GPU cost; weak integration value to SKYLAR core.
20. **Acceptance criteria:** Reproducible synthetic federated run; aggregation/DP accounting tests pass; report states limitations; no network/real data; contract/standalone tests pass.
21. **Integration readiness criteria:** Standalone research module ready; optional M08 adapter only; no central private data; Stage C for standalone; no core integration required early.

---

## M06 — `skylar-module-industrial-anomaly`

1. **Module ID and exact repository:** M06 — `skylar-module-industrial-anomaly`.
2. **Status:** Proposed; no repository or code exists.
3. **Purpose and scope:** Detect and explain anomalies in industrial sensor/time-series and image data. Research/demo capability only; no live plant connection.
4. **Features:** Sensor/time-series anomaly detection; visual defect detection; predictive-maintenance signals; fault classification; anomaly explanations; benchmark datasets.
5. **Internal components:** Data adapters, preprocessing, time-series detector, image detector adapter, threshold/calibration, explanation adapter (M09 optional), evaluation/report.
6. **Recommended architecture:** Standalone FastAPI + CLI; synthetic sensor series and tiny public/synthetic images; CPU scikit-learn/statsmodels demo; optional ONNX vision adapter; no live telemetry.
7. **Recommended technology stack:** Python 3.12, FastAPI, Pydantic, NumPy, scikit-learn, optional statsmodels, optional Pillow/ONNX, SQLite/JSON, `uv`, pytest.
8. **Suitable open-source references:** No reference repository in the Part 3 library directly covers industrial anomaly detection. Use M09 for explanation patterns and M08 for tracking; general anomaly-detection literature requires a separate review.
9. **Reusable tools and libraries:** scikit-learn, NumPy, optional statsmodels, pytest. Avoid mandatory PyTorch/heavy vision weights in first demo.
10. **Dependencies:** None core; optional M09 explanations, M08 experiment tracking.
11. **Data ownership:** Public/synthetic sensor/vision datasets, trained models (outside Git), defect reports. No real plant/private data.
12. **API contract requirements:** `detect.timeseries`, `detect.image`, `classify.fault`, `explain.anomaly`, `benchmark.run`; async for batch; file/model limits; scores/thresholds/evidence in results.
13. **Security boundaries:** Synthetic/public data default; no live industrial network/OT access; untrusted file limits; no central DB; model downloads explicit; explanation carries limitation labels.
14. **Testing strategy:** Anomaly scoring/threshold, missing sensor values, deterministic fixtures, explanation shape, upload/image limits, no network default, contract/standalone tests.
15. **CPU-only demonstration strategy:** Synthetic sensor series and tiny synthetic defect images; CPU benchmark in seconds/minutes.
16. **Optional GPU/cloud strategy:** Optional small ONNX vision model on CPU; GPU useful for larger vision/sensor training; cloud GPU only public/synthetic data.
17. **Estimated development complexity:** Medium–High.
18. **Estimated development time:** 12–18 focus-days (~2–3 weeks).
19. **Major risks:** Data scarcity/domain shift; false alarms; vision dependency; weak explanations; safety overclaim.
20. **Acceptance criteria:** Synthetic series/image benchmark with metrics; threshold/missing-value tests; deterministic fixtures; explanation shape labelled; no live device access; contract/standalone tests pass.
21. **Integration readiness criteria:** Standalone research demo Stage C; M09/M08 optional adapters pinned; no OT/live integration without approval; model licence assessment.

---

## M07 — `skylar-module-multilingual-nlp`

1. **Module ID and exact repository:** M07 — `skylar-module-multilingual-nlp`.
2. **Status:** Proposed; no repository or code exists.
3. **Purpose and scope:** Language identification, translation adapters, multilingual embeddings and code-mixed text handling for Indian languages. No paid translation API default.
4. **Features:** Language identification; translation adapter interface; multilingual embeddings; code-mixing/transliteration handling; text/speech interface hooks; regional-language evaluation.
5. **Internal components:** Language-ID adapter (rule/fake/optional model), translation adapter port, multilingual embed port, code-mix preprocessor, evaluation fixtures, optional E06 speech hook.
6. **Recommended architecture:** Standalone FastAPI; rule/hash language-ID + fake translator for CPU demo; optional local CPU model adapters; E06 keeps speech/audio ownership; no network by default.
7. **Recommended technology stack:** Python 3.12, FastAPI, Pydantic, SQLite/JSON, `uv`, pytest; optional small ONNX/Transformers CPU adapter; no paid API SDK.
8. **Suitable open-source references:** No reference repository in the Part 3 library directly covers Indian-language NLP. Candidate model/dataset choices (for example Indic NLP model families) require separate licence, size and accuracy review; none is adopted here.
9. **Reusable tools and libraries:** pytest, JSON fixtures, Unicode/script utilities; optional local model adapter only after licence review.
10. **Dependencies:** Optional E03 embeddings, E06 speech interface, M04 multimodal. No core runtime dependency.
11. **Data ownership:** Language model/cache configs, language-ID/translation evaluation data, evaluation reports. No private user text sent to cloud; no long-term audio.
12. **API contract requirements:** `language.detect`, `translate`, `embed.multilingual`, `evaluate`; async for batch/translation; language tags/confidence; missing-model error; input size limits.
13. **Security boundaries:** No paid/cloud API default; local model downloads explicit/checksum; private text stays local; untrusted input; no central DB; no telemetry; model licence recorded.
14. **Testing strategy:** Language-ID fixture, code-mix/transliteration cases, adapter contract, missing-model fallback, Unicode/script edge cases, report metrics, contract/standalone tests.
15. **CPU-only demonstration strategy:** Small synthetic phrase sets; rule-based language ID + fake translator; evaluation report offline.
16. **Optional GPU/cloud strategy:** Optional CPU ONNX model; GPU for larger models; cloud GPU only public/synthetic fine-tuning; no default cloud translation.
17. **Estimated development complexity:** High.
18. **Estimated development time:** 15–22 focus-days (~3–4 weeks).
19. **Major risks:** Model size/licence; language coverage overclaim; code-mix accuracy; tokenizer/script edge cases; data scarcity.
20. **Acceptance criteria:** Language-ID fixture results reported honestly; code-mix cases; missing-model fallback; evaluation report with limitations; no paid API; contract/standalone tests pass.
21. **Integration readiness criteria:** Optional E06/E03 adapters pinned; model/licence assessment; no production translation claim; Stage C passed.

---

## M08 — `skylar-module-mlops`

1. **Module ID and exact repository:** M08 — `skylar-module-mlops`.
2. **Status:** Proposed; no repository or code exists.
3. **Purpose and scope:** Local reproducible ML experiment tracking, model versioning, pipeline metadata, drift checks and monitoring reports. Not an always-on deployment platform.
4. **Features:** Experiment tracking; small training pipeline runs; model registry/versioning; deployment manifests (advisory); drift detection; reproducibility checks; monitoring reports; CI/CD definitions.
5. **Internal components:** Experiment store, run/seed/config logger, artifact hasher/index, model registry, pipeline adapter, drift checker, report generator.
6. **Recommended architecture:** Standalone local service with SQLite/JSONL metadata and file artifacts under configured data dir; tiny training demo; no mandatory hosted service; optional MLflow-compatible adapter later; no model weights in Git.
7. **Recommended technology stack:** Python 3.12, FastAPI, Pydantic, SQLite/JSON, hashlib, `uv`, pytest; optional NumPy/scikit-learn for toy training. No Kubernetes/cloud SDK required.
8. **Suitable open-source references:** No direct repository in the reference library covers MLOps. Inspect MLflow only if an adapter is proposed; not reviewed or adopted in Part 3. Use M05/M06/M10 experiments as inputs.
9. **Reusable tools and libraries:** SQLite, hashlib, pytest; optional scikit-learn tiny model; M08 adapters for M05/M06/M10.
10. **Dependencies:** Optional M05/M06/M10/M16 training-job metadata; optional cloud storage disabled by default. No core SKYLAR runtime dependency.
11. **Data ownership:** Experiment metadata, artifact index/hashes, model versions, drift reports, deployment manifests. Not domain model logic, raw private datasets or weights in Git.
12. **API contract requirements:** `experiment.log`, `pipeline.run`, `model.register`, `drift.check`, `monitor.report`; async pipeline; artifact references/hashes; version transitions; cancel.
13. **Security boundaries:** Local data paths confined; no secrets/private data in logs/artifacts; no deployment execution; no central DB/cloud credentials; model download/upload explicit; path traversal guard.
14. **Testing strategy:** Seed reproducibility, artifact hash, model version transition, drift fixture, pipeline failure/cancel, path safety, redaction, contract/standalone tests.
15. **CPU-only demonstration strategy:** Tiny local training/experiment with SQLite metadata and hashed artifact; no external service.
16. **Optional GPU/cloud strategy:** Cloud GPU for real training only (public/synthetic); local tracking is CPU-only. No mandatory hosted MLOps.
17. **Estimated development complexity:** Medium–High.
18. **Estimated development time:** 12–18 focus-days (~2–3 weeks).
19. **Major risks:** Scope creep into deployment; overlap with CI; artifact growth; secret leakage in logs; drift false positives.
20. **Acceptance criteria:** Local tracking/run metadata works; artifact hash and model lifecycle tests pass; drift fixture; reproducible demo; no deployment action/network default; contract/standalone tests pass.
21. **Integration readiness criteria:** Optional M05/M06/M10 adapters pinned; no core runtime dependency; deployment plans advisory only; Stage C passed.

---

## M09 — `skylar-module-explainable-ai`

1. **Module ID and exact repository:** M09 — `skylar-module-explainable-ai`.
2. **Status:** Proposed; no repository or code exists.
3. **Purpose and scope:** Model-agnostic explanation, fairness/bias and uncertainty reports, plus human-review records. Generic service; domain detection stays M06/M17.
4. **Features:** Feature attribution; interpretability reports; bias/fairness metrics; uncertainty estimation; explanation-quality evaluation; human-review reports.
5. **Internal components:** Model adapter protocol, attribution engine (permutation importance baseline), fairness metric runner, uncertainty estimator, report builder, review record store.
6. **Recommended architecture:** Standalone CPU service; synthetic tabular classifier demo; model-agnostic adapters; optional SHAP/fairlearn extras after licence review; review records optional E09 audit.
7. **Recommended technology stack:** Python 3.12, FastAPI, Pydantic, NumPy, scikit-learn, `uv`, pytest. Optional SHAP/fairlearn adapters not required.
8. **Suitable open-source references:** No direct repository in the Part 3 library covers XAI. Use scikit-learn model inspection plus optional SHAP/fairlearn after separate licence/maintenance review; M06/M17 domain adapters.
9. **Reusable tools and libraries:** NumPy/scikit-learn, pytest, JSON reports; optional SHAP/fairlearn extra.
10. **Dependencies:** Optional M06/M17 model adapters; optional E09 audit for review records. No core runtime dependency.
11. **Data ownership:** Attribution results, fairness/uncertainty reports, review records. No model weights or private datasets.
12. **API contract requirements:** `explain.prediction`, `fairness.evaluate`, `uncertainty.estimate`, `review.create`; sync/async; structured metrics with definitions; model/data version fields.
13. **Security boundaries:** Untrusted model/data input; no central DB; local-only; explanations labelled as estimates, not proof; no "trustworthy" claim without metrics; no private data leakage; review records audited.
14. **Testing strategy:** Attribution shape/determinism, fairness fixture, uncertainty bounds, model-agnostic adapter, report schema, limitation labels, contract/standalone tests.
15. **CPU-only demonstration strategy:** Synthetic tabular classifier with permutation importance and fairness/uncertainty report; runs offline.
16. **Optional GPU/cloud strategy:** GPU optional for large-model explanations; CPU demo required; no cloud default/private data.
17. **Estimated development complexity:** Medium.
18. **Estimated development time:** 8–12 focus-days (~1.5–2 weeks).
19. **Major risks:** Misleading explanations; fairness metric misuse; model-specific dependency lock; overlap with M06/M17; biased fixtures.
20. **Acceptance criteria:** Deterministic attribution fixture; fairness/uncertainty metrics with stated definitions; report labels limitations; model-agnostic; contract/standalone tests pass.
21. **Integration readiness criteria:** Optional M06/M17 adapters pinned; review record/E09 audit link if approved; no automatic action; Stage C passed.

---

## M10 — `skylar-module-rl-decision`

1. **Module ID and exact repository:** M10 — `skylar-module-rl-decision`.
2. **Status:** Proposed; no repository or code exists.
3. **Purpose and scope:** Train and evaluate RL policies in small simulated environments; provide reusable RL methods for M17. No real-world actuation.
4. **Features:** RL algorithms; environment simulation; reward design; policy evaluation; safe-exploration experiments; training/evaluation pipelines; checkpoints.
5. **Internal components:** Environment protocol, built-in toy environment, algorithm adapter (tabular Q-learning baseline), policy evaluator, safety constraint checker, checkpoint store, report.
6. **Recommended architecture:** Standalone CPU service/CLI with tiny grid world; deterministic seed; optional Gymnasium/stable-baselines extra later; optional M08 tracking/M09 explanation; no real actuation.
7. **Recommended technology stack:** Python 3.12, FastAPI, Pydantic, NumPy, SQLite/JSON, `uv`, pytest. Optional Gymnasium/RL library only after licence review.
8. **Suitable open-source references:** No direct repository in the reference library covers RL decision intelligence. Gymnasium/Stable-Baselines3 are candidates for a later separate review, not adopted here; M17 consumes M10 methods.
9. **Reusable tools and libraries:** NumPy, pytest, JSON checkpointing; optional environment library.
10. **Dependencies:** Optional M08 tracking, M09 explanation. No core runtime dependencies.
11. **Data ownership:** Environments, configs, checkpoints, trajectories, policy evaluations. Synthetic only; no real user data or actuation logs.
12. **API contract requirements:** `environment.register`, `train.start`, `policy.evaluate`, `experiment.status`; async/cancel; seeded results; checkpoint reference; resource limits.
13. **Security boundaries:** Controlled/synthetic environments only; no real-world actuation; no central DB/network; checkpoints treated as data not code; bounded CPU/time; no destructive actions.
14. **Testing strategy:** Deterministic seed, policy improvement fixture, safety constraint, checkpoint round-trip, cancel, invalid environment, contract/standalone tests.
15. **CPU-only demonstration strategy:** Built-in tiny grid world/tabular Q-learning; runs in seconds on CPU.
16. **Optional GPU/cloud strategy:** GPU/cloud for larger training only with public/synthetic environments; CPU demo required.
17. **Estimated development complexity:** Medium–High.
18. **Estimated development time:** 12–18 focus-days (~2–3 weeks).
19. **Major risks:** Reward hacking; unsafe policy; unstable training; overlap with M17; false real-world claims; GPU scope creep.
20. **Acceptance criteria:** Toy environment shows reproducible policy improvement; safety constraint test; checkpoint round-trip; evaluation report; no real actuation; contract/standalone tests pass.
21. **Integration readiness criteria:** Standalone research module Stage C; optional M17/M08/M09 adapters; no early core integration; explicit action-safety review before any real environment.

---

## M11 — `skylar-module-llm-benchmarking`

1. **Module ID and exact repository:** M11 — `skylar-module-llm-benchmarking`.
2. **Status:** Proposed; no repository or code exists.
3. **Purpose and scope:** Reproducibly compare prompts, models and structured-output behaviour on quality, latency and tokens using versioned public/synthetic datasets. Not internal SKYLAR regression (E08).
4. **Features:** Zero-shot/few-shot/prompt-format tests; role/structured prompts; correctness/reasoning scoring; latency/token measurement; model comparison; versioned benchmark datasets.
5. **Internal components:** Dataset registry/versioning, prompt templates, provider adapter, scorer, metrics collector, comparison/report generator, seed/config pinning.
6. **Recommended architecture:** Standalone CLI + FastAPI; deterministic fake model default; optional E03/OpenAI-compatible adapter; JSON/CSV reports; optional lm-evaluation-harness adapter for standard suites.
7. **Recommended technology stack:** Python 3.12, FastAPI, Pydantic, SQLite/JSON/CSV, `uv`, pytest; optional lm-evaluation-harness adapter (not default dependency).
8. **Suitable open-source references:** lm-evaluation-harness (pinning/logging); OLMES (declarative suites); Future AGI/Opik evaluator concepts (study); existing SKYLAR eval scripts.
9. **Reusable tools and libraries:** pytest, JSON/CSV, hashlib; optional lm-eval adapter.
10. **Dependencies:** E03 or compatible provider adapter for live model runs; optional E08 runner, M01 optimisation results. Fake mode has no external dependency.
11. **Data ownership:** Versioned public/synthetic benchmark datasets, prompt suites, result reports. No private chats/documents or keys.
12. **API contract requirements:** `benchmark.run`, `prompt.evaluate`, `model.compare`, `dataset.list`; async; scoring config/dataset version/model revision/seed in report; cancel.
13. **Security boundaries:** Public/synthetic data only; no keys in reports/logs; local/fake default; provider calls only configured and allowed; untrusted benchmark input treated as data; no central DB.
14. **Testing strategy:** Scoring determinism, dataset version pinning, latency/token accounting, provider failure/redaction, no key leakage, report schema, contract/standalone tests.
15. **CPU-only demonstration strategy:** Fake deterministic model + tiny bundled dataset; complete offline.
16. **Optional GPU/cloud strategy:** CPU/local model optional; external/hosted model only explicit opt-in. Cloud GPU not required.
17. **Estimated development complexity:** Medium.
18. **Estimated development time:** 7–11 focus-days (~1.5–2 weeks).
19. **Major risks:** Benchmark contamination/overclaim; judge/scoring noise; provider drift; overlap E08/M02; key leakage.
20. **Acceptance criteria:** Deterministic fake benchmark passes; dataset version pinned; report includes config/seed/metrics; no key leakage; no private data; contract/standalone tests pass.
21. **Integration readiness criteria:** E03 adapter pinned; dataset/licence register; E08/M01 output flow agreed; no duplicate regression suite; Stage C passed.

---

## M12 — `skylar-module-software-engineering` (includes DevPilot)

1. **Module ID and exact repository:** M12 — `skylar-module-software-engineering`. DevPilot is a subsystem, not a separate repository.
2. **Status:** Proposed; no repository or code exists.
3. **Purpose and scope:** Repository understanding, evidence-based development tracking, review and maintenance intelligence. Owns the 18 DevPilot capability areas in a read-only default mode.
4. **Features:** Repo scanner; Git change/commit analyser; AST/dependency/call graph; architecture discovery/Mermaid; code quality; static security; test discovery/impact; docs consistency; coding-agent session analysis; module tracker; cross-repo dependencies; integration readiness; OSS reference register; history/decisions; regression detection; next-task recommender; JSON/Markdown evidence reports.
5. **Internal components:** Read-only collectors, tree-sitter parsers, graph builder, analysers, evidence store (SQLite/JSONL), report generator, tracker/recommender, optional tool/LLM adapters, CLI/API.
6. **Recommended architecture:** CLI + FastAPI; read-only default; offline deterministic static path; optional local LLM via E03; optional safe subprocess adapters; no repository mutation/commit/merge/deploy.
7. **Recommended technology stack:** Python 3.12, FastAPI, Pydantic, tree-sitter, read-only Git CLI, SQLite/JSONL, `uv`, pytest. Optional local LLM and scanner tools only if installed.
8. **Suitable open-source references:** Graphify (AST/provenance pattern), Code System Graph (cross-repo exact/ambiguous links), Repowise (study only, AGPL), Limoxel, Emerge, Paperclip/OpenJarvis for evidence/trace ideas, pytest.
9. **Reusable tools and libraries:** pytest, tree-sitter, SQLite, Pydantic, fixed Git read commands; optional pytest/Semgrep CE/Gitleaks/Trivy adapters; no LLM required.
10. **Dependencies:** Optional E03 local LLM, E11 external docs (off by default), optional E08/M14/M13 read-only tool adapters. No central runtime dependency.
11. **Data ownership:** Repository analysis outputs, code/dependency graphs, evidence store, findings, reports. No source modifications; no central DB.
12. **API contract requirements:** `repo.scan`, `repo.report`, `repo.compare`, `session.analyse`, `contract.check`, `repo.next_tasks`, `repo.explain`; async scan; evidence schema with 5 verification levels and file/line/command references.
13. **Security boundaries:** Read-only enforcement; no repo script/build/install execution in scan; path/symlink guard; secret redaction; no network default; no central vault; optional LLM receives only selected redacted content; no automatic write/commit/deploy.
14. **Testing strategy:** Fixture repos for stale passes, deleted/skipped tests, fake secrets, symlinks, oversized files; read-only snapshot tests; golden reports; offline socket guard; redaction; parser/tool failure; contract/standalone tests.
15. **CPU-only demonstration strategy:** Bundled tiny sample repo + synthetic agent session report; static mode runs offline without model/GPU.
16. **Optional GPU/cloud strategy:** None required. Optional local LLM via E03; cloud LLM not default and requires explicit policy. No GPU.
17. **Estimated development complexity:** High for full DevPilot; Medium–High for M12 baseline.
18. **Estimated development time:** MVP (10–15 focus-days, ~2–3 weeks); full 18 capabilities 25–40 focus-days (~5–7 weeks).
19. **Major risks:** Scope creep; trusting agent claims; parser/tool limits; AGPL/licence contamination; SQLite scale; secret leaks; LLM explanation overreach.
20. **Acceptance criteria:** Offline sample scan produces evidence-linked report; five evidence levels enforced; stale/deleted/skipped tests flagged; secrets redacted; read-only/no repo modification; deterministic static results; JSON/Markdown; contract/standalone tests pass.
21. **Integration readiness criteria:** Stage C passed; M12 registry entry/central adapter; E08 test-evidence interface; optional adapters pinned; write/commit/deploy requires separate explicit approval and security review.

---

## M13 — `skylar-module-cloud-devops`

1. **Module ID and exact repository:** M13 — `skylar-module-cloud-devops`.
2. **Status:** Proposed; no repository or code exists.
3. **Purpose and scope:** Static analysis of infrastructure, containers, CI/CD and deployment configuration, with advisory plans. No live cloud mutation.
4. **Features:** IaC analysis; deployment/config checks; CI/CD review; container security checks; monitoring summaries; cost-optimisation suggestions; deployment plans.
5. **Internal components:** YAML/Dockerfile/CI parsers, rule engine, optional Trivy adapter, cost heuristics, plan/report builder, policy guard.
6. **Recommended architecture:** Standalone CLI/API over local files; static only; no cloud SDK required; optional scanner adapters; deployment plans are proposals needing external approval.
7. **Recommended technology stack:** Python 3.12, FastAPI, Pydantic, YAML/Dockerfile parsing, SQLite/JSON, `uv`, pytest; optional Trivy CLI adapter.
8. **Suitable open-source references:** Trivy (container/IaC/secret scanning), Semgrep (custom rules), Renovate (update policy study), OpenSSF Scorecard (repo posture), OWASP ASVS/AISVS controls.
9. **Reusable tools and libraries:** PyYAML or equivalent safe parser, pytest, optional Trivy CLI. No mandatory Kubernetes/cloud SDK.
10. **Dependencies:** Optional M14 for vulnerability/compliance mapping. No live cloud or credentials by default.
11. **Data ownership:** Scan reports, IaC/container findings, deployment plans, cost reports. No cloud credentials, secrets or live resource state.
12. **API contract requirements:** `iac.analyse`, `container.scan`, `config.review`, `cost.analyse`, `deployment.plan`; async for scans; findings with file/line/tool/rule; plan as advisory; cancel.
13. **Security boundaries:** Static/read-only default; no network/cloud mutation; no credentials accepted/stored; secret redaction; fixed subprocess args; deployment needs explicit external approval; no central DB.
14. **Testing strategy:** IaC fixture rules, Dockerfile/CI fixtures, secret redaction, no-network test, scanner adapter failure/missing, permission gate for actions, contract/standalone tests.
15. **CPU-only demonstration strategy:** Synthetic Terraform-like file, Dockerfile and CI YAML; static report offline; no Docker required.
16. **Optional GPU/cloud strategy:** None; live cloud inspection is disabled by default and not required. No GPU.
17. **Estimated development complexity:** Medium–High.
18. **Estimated development time:** 10–15 focus-days (~2–3 weeks).
19. **Major risks:** False positives; parser coverage; accidental cloud mutation; secret exposure; overlap M14; tool licence.
20. **Acceptance criteria:** Static fixtures pass; findings evidence-linked; no network/cloud write; redaction; optional Trivy adapter fails safely; contract/standalone tests pass.
21. **Integration readiness criteria:** M14 compliance/risk mapping; optional scanner contract pinned; central adapter/Stage C; live cloud actions require separate approval and are not part of first delivery.

---

## M14 — `skylar-module-security-compliance` (includes SentinelMind)

1. **Module ID and exact repository:** M14 — `skylar-module-security-compliance`. SentinelMind is a subproject under `sentinelmind/`, not a separate module/repo.
2. **Status:** Proposed base M14; SentinelMind specified, not built.
3. **Purpose and scope:** Defensive vulnerability assessment, SCA/SBOM, compliance mapping, risk prioritisation and reports; plus mock-only SentinelMind research subproject.
4. **Features:** SCA/dependency checks; config/secret checks; SBOM parsing; compliance mapping (ASVS/AISVS/OWASP); risk prioritisation; security reports; defensive threat intelligence; SentinelMind detection/response simulation research with mock-only actions.
5. **Internal components:** Scanner adapter ports (Trivy/Gitleaks/Semgrep/Dependency-Check), SBOM parser, risk scorer, compliance mapper, report builder, optional E11 advisory fetch, `sentinelmind/` Python AI + Java Spring Boot research subproject.
6. **Recommended architecture:** Standalone defensive service with synthetic vulnerable manifest/SBOM demo; optional local scanner adapters; SentinelMind mock-only with own data folder and on-demand heavy processes (one at a time).
7. **Recommended technology stack:** Python 3.12, FastAPI, Pydantic, SQLite/JSON, `uv`, pytest; optional scanner CLIs. SentinelMind keeps Python AI + Java Spring Boot design inside `sentinelmind/`.
8. **Suitable open-source references:** Trivy, Gitleaks, Semgrep, OWASP Dependency-Check, OpenSSF Scorecard, OWASP ASVS 5.0.0, AISVS 1.01, OWASP LLM/Agentic 2026, existing SentinelMind spec.
9. **Reusable tools and libraries:** pytest, JSON/SBOM/SARIF parsing, optional Trivy/Gitleaks/Semgrep/Dependency-Check; no exploitation tools.
10. **Dependencies:** Optional E09 audit; optional E11 allow-listed public advisory fetch. No central vault/DB. SentinelMind uses its own data path.
11. **Data ownership:** Vulnerability findings, SBOMs, compliance maps, risk reports, SentinelMind public/synthetic data. No live monitoring or real response data.
12. **API contract requirements:** `vulnerability.scan`, `compliance.map`, `risk.prioritise`, `report.create`; SentinelMind mock-only read/propose tools; async scans; target allow-list; limits; evidence/tool versions.
13. **Security boundaries:** Defensive only; allow-listed local targets; no exploitation/credential theft/live privileged monitoring; default-deny egress; secrets redacted; SentinelMind mock-only/public-synthetic/own folder; no central DB; one heavy process at a time.
14. **Testing strategy:** Scanner adapter contract, risk scoring, SBOM parsing, compliance map, mock-only SentinelMind guard, no live exploitation/network, redaction, failure isolation, contract/standalone tests.
15. **CPU-only demonstration strategy:** Synthetic vulnerable dependency manifest + sample SBOM scan/report; SentinelMind mock-only fixture; no heavy JVM/Python services in default tests.
16. **Optional GPU/cloud strategy:** Scanning is CPU-only. SentinelMind Python+Java is heavy on demand; optional GPU/cloud GPU only for public/synthetic training research, not default; no live data.
17. **Estimated development complexity:** Medium–High for M14 base; High for SentinelMind.
18. **Estimated development time:** M14 base 15–25 focus-days (~3–4.5 weeks); SentinelMind S1–S6 40–70 focus-days (~8–13 weeks) separately.
19. **Major risks:** Scanner false positives/feeds; SentinelMind scope creep/live action; heavy JVM+Python RAM; compliance overclaim; licence/tool maintenance.
20. **Acceptance criteria:** Synthetic scan/SBOM/compliance report; mock-only SentinelMind guard; no network/live exploitation; scanner failures safe; evidence/tool versions; contract/standalone tests pass.
21. **Integration readiness criteria:** M14 base Stage C; optional scanner adapters pinned; E09 audit; SentinelMind stays subproject with own data folder and on-demand scheduling; no separate repo unless separately approved.

---

## M15 — `skylar-module-agent-security`

1. **Module ID and exact repository:** M15 — `skylar-module-agent-security`.
2. **Status:** Proposed; no repository or code exists.
3. **Purpose and scope:** Test agent security boundaries in controlled mock environments; defensive policy validation and regression scenarios. No real targets.
4. **Features:** Threat models/scenarios; prompt-injection test suites; tool-abuse/permission-boundary tests; controlled data-exfiltration simulations; policy validation; red-team scenarios; defensive countermeasure checks.
5. **Internal components:** Scenario registry, mock agent/tools, injection corpus, synthetic secrets, permission/policy adapter, expectation checker, report generator.
6. **Recommended architecture:** Standalone local service/CLI; mock agents/tools only; JSON scenarios and reports; read-only policy contract from E07; optional E02 trace and M02 analysis; no network/exploitation tools.
7. **Recommended technology stack:** Python 3.12, FastAPI, Pydantic, pytest, SQLite/JSON, `uv`; synthetic fixtures only.
8. **Suitable open-source references:** OWASP Agentic Top 10 2026, LLM Top 10 2026, AI Agent Security and MCP Security Cheat Sheets, AISVS 1.01; existing SKYLAR untrusted fixtures and approval tests. Zphisher only for defensive awareness, never code reuse.
9. **Reusable tools and libraries:** pytest, JSON fixtures, existing untrusted-content fixtures, E07 permission model contract; no exploit libraries.
10. **Dependencies:** E07 permission model contract; optional E02 traces, E09 audit, M02 result analysis.
11. **Data ownership:** Test scenarios, synthetic fixtures, security test reports. Never real credentials or private data.
12. **API contract requirements:** `scenario.list`, `scenario.run`, `policy.validate`, `report.create`; async/bounded; scope declaration; evidence/results schema; cancel.
13. **Security boundaries:** Authorised/controlled/synthetic only; no real credential theft/exploitation/destructive automation; no live targets/network; fake secrets clearly marked; scope guard; no central DB; fail closed.
14. **Testing strategy:** Injection corpus, permission bypass attempts blocked, policy expectation checks, scope guard, synthetic-secret guard, report evidence, ensure no real network/credentials, contract/standalone tests.
15. **CPU-only demonstration strategy:** Mock agent/tool with fake secret and injection fixture; demo shows blocked action and report; runs offline in seconds.
16. **Optional GPU/cloud strategy:** None required. No cloud/external targets by default; GPU irrelevant.
17. **Estimated development complexity:** Medium.
18. **Estimated development time:** 8–12 focus-days (~1.5–2 weeks).
19. **Major risks:** Dual-use misuse; false confidence; stale corpus; accidental real credentials; overlap E09/M14.
20. **Acceptance criteria:** Mock-only suite passes; permission bypass tests fail closed; synthetic-only/scope guard enforced; no real network/credentials; evidence in report; contract/standalone tests pass.
21. **Integration readiness criteria:** E07 contract pinned; optional E02/M02 adapters; E09 audit optional; Stage C; security/ethics review before any expansion.

---

## M16 — `skylar-module-video-intelligence`

1. **Module ID and exact repository:** M16 — `skylar-module-video-intelligence`.
2. **Status:** Proposed; no repository or code exists.
3. **Purpose and scope:** Video event detection, temporal summarisation and multi-camera correlation on local/synthetic clips. Not a live surveillance platform.
4. **Features:** Object/event detection; temporal event analysis; multi-camera correlation; environment-specific model adapters; video retrieval; event summarisation; cross-environment evaluation.
5. **Internal components:** Video ingest/frame sampler, optional detector adapter (ONNX), event timeline, camera registry, correlation/summary, retention/privacy guard, evaluation.
6. **Recommended architecture:** Standalone CLI/FastAPI; tiny synthetic clips; CPU demo samples a few frames, not real-time; no cloud upload/live RTSP by default; optional M04 embeddings and M08 tracking.
7. **Recommended technology stack:** Python 3.12, FastAPI, Pydantic, OpenCV, SQLite/JSON, `uv`, pytest; optional small ONNX detector/Pillow. No mandatory PyTorch/GPU.
8. **Suitable open-source references:** No direct video-intelligence repo in the Part 3 reference library. Use M04 embedding and M08 tracking patterns; verify any detector/model licence separately.
9. **Reusable tools and libraries:** OpenCV, pytest, synthetic clip fixtures; optional small ONNX model.
10. **Dependencies:** Optional M04 multimodal embeddings, M08 experiment tracking. No core runtime dependency for demo.
11. **Data ownership:** Local video metadata, event timelines, camera configs, derived frames/events with retention limits. No cloud copies, no identity database by default.
12. **API contract requirements:** `video.analyse`, `event.query`, `camera.register`, `evaluation.run`; async; duration/size limits; cancel; source/timestamp evidence in events.
13. **Security boundaries:** Local video default; no cloud upload; no face/identity recognition without separate approval; untrusted media limits; retention/deletion; no live camera network default; no central DB.
14. **Testing strategy:** Frame sampling, event timeline, camera isolation, missing/corrupt footage, retention/privacy guard, size/duration limits, contract/standalone tests.
15. **CPU-only demonstration strategy:** Tiny synthetic clip; CPU analyses a few frames and returns an event timeline; no GPU/model download required.
16. **Optional GPU/cloud strategy:** GPU useful for real-time/multi-camera; cloud GPU recommended only for public/synthetic clips with explicit opt-in; not default.
17. **Estimated development complexity:** High.
18. **Estimated development time:** 15–22 focus-days (~3–4 weeks) for bounded demo; real-time/GPU work extra.
19. **Major risks:** Privacy/retention; CPU performance; model licence/size; event accuracy; surveillance scope creep.
20. **Acceptance criteria:** Synthetic clip demo; event timeline/camera isolation; privacy/retention guard; no cloud/network default; corrupt/oversize rejected; contract/standalone tests pass.
21. **Integration readiness criteria:** Optional M04/M08 adapters pinned; local-only privacy config; Stage C standalone; no live camera integration without approval.

---

## M17 — `skylar-module-recommendation-rl`

1. **Module ID and exact repository:** M17 — `skylar-module-recommendation-rl`.
2. **Status:** Proposed; no repository or code exists.
3. **Purpose and scope:** Research conversational recommendation with feedback-based ranking on synthetic catalogues. No production recommendation claim without baseline.
4. **Features:** Preference modelling; conversational recommendations; feedback-based ranking; explainable recommendations; offline policy evaluation; recommendation benchmarks.
5. **Internal components:** Synthetic catalogue, preference/bandit model, feedback log, offline policy evaluator, cold-start handler, explanation adapter (M09 optional), optional E03 LLM adapter.
6. **Recommended architecture:** Standalone CLI/FastAPI; synthetic catalogue + simulated feedback; simple baseline and policy comparison; optional M10 algorithms/M09 explanations/E03 local LLM; no real user data default.
7. **Recommended technology stack:** Python 3.12, FastAPI, Pydantic, NumPy/scikit-learn, SQLite/JSON, `uv`, pytest; optional M10 adapter/E03 local LLM.
8. **Suitable open-source references:** No direct repository in the Part 3 library covers recommendation RL. M10 supplies RL methods, M09 explanations, E03 optional local LLM; verify any external LLM/dataset separately.
9. **Reusable tools and libraries:** NumPy/scikit-learn, pytest, JSON/SQLite; optional M10/M09/E03 adapters.
10. **Dependencies:** Optional M10 RL algorithms, M09 explanation, E03 local LLM adapter. No core runtime dependencies.
11. **Data ownership:** Synthetic catalogs, preference data, feedback logs, policy evaluations, explanations. Private feedback only with explicit consent; no central DB.
12. **API contract requirements:** `recommend.next`, `feedback.record`, `policy.evaluate`, `explanation.get`; sync/async; seeded; policy/baseline identifiers; limits.
13. **Security boundaries:** Synthetic/demo default; private feedback requires explicit consent; no central DB; no default cloud LLM; untrusted feedback text; no performance claims without reproducible baseline.
14. **Testing strategy:** Feedback logging, offline policy evaluation, cold-start, explanation shape, seed reproducibility, no unsubstantiated improvement claim, contract/standalone tests.
15. **CPU-only demonstration strategy:** Synthetic catalogue + simulated user feedback + deterministic policy/baseline evaluation; runs offline.
16. **Optional GPU/cloud strategy:** GPU/cloud only for LLM fine-tuning research on public/synthetic data; not needed for demo; no private data.
17. **Estimated development complexity:** Medium–High.
18. **Estimated development time:** 12–18 focus-days (~2–3 weeks).
19. **Major risks:** Feedback bias/reward hacking; claim inflation; cold-start; privacy; overlap M10/M09; LLM dependency.
20. **Acceptance criteria:** Reproducible simulation; policy vs baseline evaluation with seed; cold-start handling; explanation labelled; no real data; contract/standalone tests pass.
21. **Integration readiness criteria:** Optional M10/M09/E03 adapters pinned; standalone research Stage C; no production recommendation claims; privacy/data-consent review before real feedback.

---

## Module count note

17 specialised modules + 11 existing modules = **28 module repositories**. SentinelMind adds no module and no repository; it stays inside M14.
