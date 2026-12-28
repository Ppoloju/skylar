# SentinelMind — research: cybersecurity, and the token economy

The research half of the project, kept in one place: what is being asked, why, how it is
measured, and what the outside literature already answers. It is derived from
[the specification](../../docs/01-idea-and-vision/idea/README.md) — Section 15.10 (the sub-module rules) and Appendix A (the SentinelMind
blueprint) — plus independent internet research carried out on **30 November 2026**.

**the specification is not modified by this file.** It stays the single source of truth for scope, and
its ledger (Section 16, Appendix J) is the only place a task is ticked. Nothing here is a
status change: the module is still **specified, not built**.

What this file adds that the specification does not have:

1. Every research item from Appendix A, collected and read as one argument rather than a
   summary — layers, modules, objectives, hypotheses, maths, data, experiments.
2. A **synthesis**: how the ten modules actually compose into one pipeline, where the
   dependencies and the feedback edges are, and which claims are the real contribution once
   the published work is subtracted.
3. A **step-by-step plan** (S1 to S6) with a checkable artefact for each step.
4. **Verified literature, datasets and standards** with links, licences and dates — because
   the specification says plainly that its own five literature anchors were never checked. Three of
   them now have corrections.

## Two tracks in one file

| Part | Track | Answers |
|---|---|---|
| I to VI | SentinelMind, the cybersecurity sub-module | Is the detection-and-response thesis defensible, and what is already published? |
| VII | Token economy, for SKYLAR and for the operator's own research | How do you send fewer tokens, and process each one faster, and what has actually been measured? |

The second track exists because it is the direction the operator chose explicitly, and because
it uses the same skills as the first: evaluation discipline, small models, and honesty about
hardware. It is **not** part of SentinelMind's scope and does not change its contribution
claims. Parts I to VI are unaffected by Part VII.

Read the specification Section 15.10 and Appendix A first if the module boundary is unfamiliar. Read
this file when you are about to do research work — reading, experiment design, or writing.

---

## Part I — Understanding

### 1. The thesis in one page

Security telemetry is fragmented: a firewall sees flows, a host agent sees processes, the
directory sees logons, the EDR sees file writes, and a threat report describes a technique in
prose. Each source on its own supports a detector that is right about its own slice and blind
to the rest. Detection tools also stop at the alert. An alert is not a decision, a decision is
not an action, and an action is not a result: "we blocked it" and "the flow actually stopped"
are different claims, and most systems only prove the first.

SentinelMind's answer is **not one large model**. It is a set of small, separately testable
models joined by a shared evidence, risk and response contract, so that every conclusion can
be traced to an event, and every action to a decision and a verification.

The loop, in the order data moves:

```
telemetry → normalised events → behaviour + known-threat scores → incident graph
        → threat-intelligence grounding → risk & uncertainty → policy-checked response
        → recovery verification → feedback & drift monitoring → (back to the models)
```

Six properties distinguish this loop from a classifier with a dashboard:

| Property | Where it lives | Why it is the contribution |
|---|---|---|
| Heterogeneous temporal fusion | M02, M05 | Correlate *host, identity and network* events across time, not just alerts of one kind |
| Evidence grounding | M06, M07 | Every claim cites an event id or a technique id; similarity never proves an attack |
| Uncertainty-aware risk | M07 | High risk with high uncertainty means "investigate", not "act" |
| Policy-constrained response | M08 | The action set is filtered by policy before it is scored, and it is simulated |
| Closed-loop verification | M09 | Success is measured on the system, not on the API's acknowledgement |
| Adaptation without forgetting | M10 | Update only through validated offline candidates; watch for drift and poisoning |

### 2. What "research" means here

Two different things are called research in this project, and they must not be confused:

- **The research framework** (S1 to S6). Public datasets, reproducible experiments, ablations,
  baselines, a protocol fixed before results are seen. Its product is evidence.
- **The engineering platform** (the Java side, the API, the dashboard). Its product is a system
  that demonstrates the evidence. A working demo is not a result; a result is a measured
  comparison under a protocol someone else could repeat.

The rule from Appendix A that follows from this: *prefer valid experiments over rushing.* A
narrow, honest experiment on two datasets beats ten models with no ablation.

### 3. Scope and the safety boundary

Copied from Appendix A, because every later section assumes it:

- Public datasets, synthetic attack sequences, isolated virtual machines, controlled network
  simulations, mock defensive actions and test accounts only.
- The first system never changes real production systems, runs unverified commands, disables
  accounts or alters network settings. All response actions are **simulated**.
- `module.yaml` declares `mode: mock_only`, `allowed_hosts: []`, and five read-risk tools.
  SentinelMind's own policy engine stays the authority even when SKYLAR relays an approval.
- Real deployment would need authorisation, access control, rollback and audit logging —
  none of which is in scope for the prototype.
- Data never crosses boundaries: no vault, no core database, datasets live outside Git in
  `D:\Datasets\sentinelmind`.

### 4. Where the pieces came from

| Source | What it contributes |
|---|---|
| the specification §15.10 | Module isolation rules, manifest, folder layout, build order S1 to S6 |
| the specification Appendix A.1 to A.2 | Why it is a sub-module, and the boundary table |
| the specification Appendix A.3 | The read-only adapter contract to SKYLAR's Security Advisor |
| the specification Appendix A.5 | The whole blueprint: title, layers, modules, objectives, maths, data, experiments |
| the specification Appendix A.6 | Fit with the laptop (one heavy workload at a time, Colab for training) |
| `modules/sentinelmind/module.yaml` | The enforced permissions and ports |
| This file, Part IV | What the internet says about each of those claims, as of 30 Nov 2026 |

---

## Part II — The research items, complete

Everything from Appendix A.5 that states an aim, a question or a measurement, in one place and
in a fixed order: layers, modules, objectives, questions, hypotheses, contributions, maths.

### 5. The seven layers

Each layer has one job, one input and one output. Layers are a reading order, not a process
boundary — the modules are the process boundary.

| # | Layer | Job | Consumes | Produces |
|---|---|---|---|---|
| 1 | Multi-environment monitoring | Get events out of PCs, networks, servers, cloud and IoT | Dataset files first; live telemetry later | Raw records with provenance |
| 2 | Security data intelligence | One schema, one clock, one entity model | Layer 1 output | Normalised events, features |
| 3 | Predictive AI and NLP engine | Score behaviour and known threats; read reports | Layer 2 events, documents | Anomaly scores, detections, indicators |
| 4 | Threat correlation and intelligence | Join events into incidents, attach techniques | Layer 3 output, ATT&CK, KEV, NVD | Incidents with evidence |
| 5 | Intelligent prevention and response | Decide, authorise, simulate, log | Incidents, risk policy | Response proposals + audit |
| 6 | Recovery and verification | Prove the state is restored | Post-action telemetry, backups, configs | Verification verdict per check |
| 7 | Continuous learning and adaptation | Stay correct under change | Outcomes, drift reports, feedback | Validated offline model candidates |

**The dependency that matters:** layers 5 and 6 need the incident model from layer 4 to mean
anything, and layer 7 needs labels that only come from layer 6 verdicts. A framework that
builds layer 3 well and skips 4 through 7 is a detector; the contribution is the loop.

### 6. The ten modules

Appendix A's M01 to M10 with the engineering detail added: what enters, what leaves, what
implements it, and when it counts as done.

| ID | Module | In | Out | Method (from Appendix A) | Done when |
|---|---|---|---|---|---|
| M01 | Telemetry Collector | Dataset files, later agents | Raw records + provenance | Ingestion adapters, one per source | A re-run from the same file gives byte-identical rows |
| M02 | Event Normalizer | Raw records | Common event schema | Mapping, UTC, entity resolution, feature build | Schema validation rejects a record missing provenance |
| M03 | Behaviour Intelligence | Normalised events | `A_t` per entity/window | Isolation Forest, autoencoder | Score is calibrated on validation data, not test |
| M04 | Threat Detection Engine | Normalised events | Known/unknown class scores | Random Forest, XGBoost, Transformer | Beats the rule-based baseline on held-out families |
| M05 | Temporal Correlation Engine | Scores + events | Incident graph, sequences | LSTM, temporal Transformer, GraphSAGE | Incidents beat isolated-event F1 on the same data |
| M06 | NLP Threat Intelligence | Reports, ATT&CK, CVE text | Indicators, technique links | Sentence-BERT, BERT NER, retrieval | Every extracted indicator resolves to a source span |
| M07 | Risk and Decision Engine | Scores, graph, intel | Ranked incidents + uncertainty + abstention | Weighted fusion, calibration | High-uncertainty cases abstain instead of acting |
| M08 | Response Policy Engine | Ranked incident, policy | Validated, simulated, logged action | Policy filter then scoring | No action outside the allow-list can be produced |
| M09 | Recovery Verification Engine | Post-action state | Pass/fail per mandatory check | Integrity, containment, config, backup checks | Success requires all mandatory checks, not a high average |
| M10 | Adaptive Learning Engine | Outcomes, drift signals | Candidate models, drift report | Drift detection, validated offline updates | A drifted model is caught before quality is reported |

the specification states M01's first scope explicitly and it is easy to lose: **start with dataset
ingestion, not privileged live monitoring.** Live collection on a laptop invites permission
problems, privacy problems and irreproducible captures. Datasets first, always.

### 7. Research objectives RO1 to RO10

The blueprint's list, with the observable each one is judged on:

| ID | Objective | Observable that settles it |
|---|---|---|
| RO1 | Common event representation across sources | One schema ingests at least three dataset families without lossy hacks |
| RO2 | Detect abnormal and malicious behaviour | Recall/precision on held-out data vs a baseline |
| RO3 | Detect sequences and predict progression | Detection delay and lead time on ordered incidents |
| RO4 | Extract actions from reports with NLP | Indicator/technique extraction precision with source spans |
| RO5 | Correlate events with known techniques | Technique-mapping accuracy against an ATT&CK-labelled subset |
| RO6 | Calibrated, uncertainty-aware risk | Reliability curve; abstention rate on ambiguous cases |
| RO7 | Policy-constrained response | Unsafe-action rate in simulation, must be zero for blocked classes |
| RO8 | Verify containment and recovery | Verification accuracy vs ground-truth system state |
| RO9 | Continual learning under change | Performance retention after a drift event; forgetting measured |
| RO10 | Evaluate the whole framework | EXP01 to EXP10 run end-to-end under one frozen protocol |

### 8. Research questions, hypotheses and what would falsify each

A hypothesis that cannot fail is not a hypothesis. The right-hand column is the test the
protocol must be able to produce.

| RQ | Question | Hypothesis | Falsified if |
|---|---|---|---|
| RQ1 | Does multi-source temporal correlation beat isolated event classification? | H1: yes, on incidents | Incident-level F1 is not higher than the best per-event detector with the same budget |
| RQ2 | Can behavioural models find unseen attack patterns cross-dataset? | H2: generalisation is partial but real | Cross-dataset recall collapses to chance, or only holds within one family |
| RQ3 | Does NLP threat-intelligence correlation improve investigation quality and traceability? | H3: yes, measurably | Explanations are no more correct than a no-retrieval LLM baseline, judged blind |
| RQ4 | Can uncertainty-aware, policy-constrained planning reduce harmful automated actions? | H4: yes | Unsafe-action rate is unchanged when uncertainty and policy are removed (ablation) |
| RQ5 | Can recovery verification tell real resolution from merely fewer alerts? | H5: yes | Verification agrees with the naive "fewer alerts" proxy on most incidents |
| RQ6 | Can feedback-driven adaptation keep quality under change without poisoning or forgetting? | H6: yes, within bounds | Drift causes unmitigated degradation, or adaptation degrades old classes (forgetting) |

**Order of work matters here.** RQ1 and RQ2 are answerable with S2 and S3 alone; RQ3 and RQ4
need S4; RQ5 needs the Java platform's state model (S5); RQ6 needs history, so it is last.

### 9. Contributions N1 to N4, and the rule that governs them

| ID | Claimed contribution |
|---|---|
| N1 | Heterogeneous temporal threat-evidence fusion across host, identity and network |
| N2 | Evidence-grounded threat reasoning (every statement traceable to an event or technique) |
| N3 | Risk- and safety-constrained defensive decisions (policy before score, abstention on uncertainty) |
| N4 | Closed-loop recovery verification (success is verified on the system, not on acknowledgement) |

The rule, verbatim in spirit: **each must be compared with the closest published work,
including 2025 to 2026 papers. If someone already showed it, refine the question instead of
calling it new.** Part IV does that comparison, and the result is not comfortable for N1, N2
or N4 as originally worded — each shrinks, and the honest version of each is written there.

### 10. The maths, explained

Appendix A gives the formulas in plain form. Here is what each symbol is, how it is computed,
and the trap in it.

**Event and encoding.** `e_i = (time, source, user, device, activity, features)`, encoded to
`z_i = f(e_i)`. `f` is a learned or fixed encoder; the schema guarantees the six fields exist
for every source. Trap: encoding time as a raw timestamp encourages the model to memorise the
dataset's calendar instead of behaviour — feed cyclical time features and never the absolute
date into a classifier.

**Anomaly score.** `A_t = g(z_t)`, calibrated on validation data. `g` is Isolation Forest or an
autoencoder; calibration means the raw score is mapped to a comparable quantile so a threshold
means the same thing across entities. Trap: an uncalibrated autoencoder's reconstruction error
scales with activity volume, so busy hosts look anomalous.

**Event graph.** `G = (V, E)` with edges for same account, same device, address proximity, time
proximity, shared resource and related indicator. Message passing as in GraphSAGE. Trap: the
edge set encodes your hypothesis — if only "same user" edges exist, the graph can never
express lateral movement, and a null result says more about the edges than the model.

**Similarity.** `S(q, r) = cosine(v_q, v_r)` between a query and a retrieved report passage.
The rule attached to it in the blueprint is a design constraint, not a comment: **similarity
alone never proves an attack.** It is an input to risk, never a verdict.

**Risk.** `R_t = w_a·A_t + w_s·S_t + w_g·G_t + w_i·I_t`, weights chosen on validation data, not
the test set. `A` anomaly, `S` similarity, `G` graph/neighbour evidence, `I` intelligence match.
Add an uncertainty term: high risk with high uncertainty triggers **investigation**, not a
disruptive action. Trap: fitting the four weights on the test set is the most common way a
risk-fusion result becomes unreproducible.

**Response.** `a* = argmax over allowed actions of [benefit − cost − harm − uncertainty]`.
Abstain when evidence is thin or policy forbids. Note the word *allowed*: the policy filter
runs **before** the argmax, so an unsafe action cannot win on score.

**Recovery.** `V = α·integrity + β·containment + γ·access_restored + δ·monitoring_health`, and
success requires **all mandatory checks to pass**, not a high weighted average. The weighted
sum is a report card; the mandatory set is the gate. Conflating them is how a system declares
recovery while one control is still down.

---

## Part III — Data, protocol and experiments

### 11. Datasets, with what was verified

Appendix A lists the datasets. The table below adds the facts needed to actually use them,
checked on the official pages on 30 November 2026. **Verify the licence again before you
download**, and never commit the files.

| Dataset | Question it serves | Verified facts | Licence / condition |
|---|---|---|---|
| CIC-IDS2017 | Network baselines, web and brute-force behaviour | 5 days (3 to 7 Jul 2017), 80+ CICFlowMeter features, labelled flows + pcaps + CSVs | "Publicly available for researchers"; cite Sharafaldin, Lashkari, Ghorbani (ICISSP 2018) |
| CSE-CIC-IDS2018 | Scale, infiltration, per-machine logs | 50 attack machines, 420 PCs, 30 servers; daily pcaps plus Windows and Ubuntu event logs; from S3 without an AWS account | Per the UNB page; cite the same ICISSP 2018 paper |
| UNSW-NB15 | Independent network test set | IXIA PerfectStorm, Cyber Range Lab, UNSW Canberra; hybrid real-normal plus synthetic attack traffic | Free for academic research in perpetuity; commercial use needs agreement; cite the five listed papers |
| CICIoT2023 | IoT attack classes | 47 features, 33 attacks in 7 categories, 2.77 GB, paper Neto et al., Sensors 23(13):5941 | Creative Commons Attribution (IEEE DataPort record) |
| IoT-23 | Real IoT malware traffic | 20 malware + 3 benign captures (v1), 21.5 GB, ~760M packets, ~325M labelled flows, 2018 to 2019, CTU Prague | Zenodo DOI 10.5281/zenodo.4743746; v2 exists with 8 benign captures |
| LANL cyber events | Identity and lateral movement | `auth` 7.2G, `proc` 2.2G, `flows` 1.1G, `dns` 177M, `redteam` 4.8K; email + intended use required | CC0; approved release LA-UR-15-23810 |
| BETH | Host process behaviour, unsupervised | 8,004,918 events, 23 honeypots, ~5 non-contiguous hours, 14 raw process features; only the test set contains an attack | Kaggle `katehighnam/beth-dataset`; paper CAMLIS 2021 (CEUR Vol-3095 paper 1) |
| ADFA-LD | Syscall sequences, host | Ubuntu 11.04, 2013, syscall-number sequences, ~17 MB unpacked | Free for academic research; commercial strictly prohibited. Original CloudStor link is dead — use the COMIDDS mirror and say so in the paper |
| LogHub | Log parsing, sequences | Collection of system logs incl. distributed-system sets; Loghub-2.0 on Zenodo | Freely usable for research with attribution to the repo URL and citation of the ISSRE 2023 paper |
| CIC-MalMem-2022 | Memory-dump malware | 58,596 records, 29,298 benign and 29,298 malicious, 5 malware categories | Per the UNB page; cite Carrier et al., ICISSP 2022 |
| EMBER 2017 / 2018 | Static PE malware features | 1.1M and 1.0M PE files, JSON-lines features via LIEF, sha256 published per tarball | Read `LICENSE.txt` in the repo before publishing; the Kaggle mirror states CC BY-NC-SA 4.0, so treat as non-commercial |
| MITRE ATT&CK | Technique grounding | STIX 2.1 collections for Enterprise, Mobile, ICS; ATT&CK spec 3.3.0; `stix2` and `mitreattack-python` clients | Pin a specific release; ATT&CK terms of use apply |
| NIST NVD | CVE context | CVE API 2.0 at `services.nvd.nist.gov/rest/json/cves/2.0` with offset paging, plus 2.0 JSON feeds | Public; rate limits apply, cache locally |
| CISA KEV | Exploited-in-the-wild signal | CSV, JSON and JSON schema; ~1,800 entries at the time of checking; weekday updates | Public; licence file published alongside the feed |

**Rules that come with the data** (Appendix A, unchanged):

- Do not merge incompatible datasets into one table. Separate pipelines, explicit adapters.
- Keep originals untouched; never invent a label; unknown stays unknown.
- Store provenance per row; separate personal identifiers from research features.
- Each experiment names the dataset it uses and why that dataset can answer its question.

**The dataset traps worth writing down once:**

1. **CIC-IDS2017/2018 saturation.** Published results near 99 percent on these sets are common
   and do not transfer. Treat them as a sanity check, not a leaderboard, and deduplicate
   near-identical flows before splitting (the Engelen et al. CICIDS2017 troubleshooting study is
   the usual reference — confirm it during S1).
2. **LANL/BETH/ADFA are single-organisation.** Cross-dataset claims must cross an organisation
   boundary, not just a file boundary.
3. **Attack-family overlap.** A held-out family must be excluded from model selection too, or
   the "unknown attack" claim is circular.
4. **Time zones and clock skew.** Everything to UTC at ingestion; record the original zone.

### 12. The common event schema

`event_id`, `timestamp` (UTC), `environment`, `source`, `user_id`, `device_id`, `event_type`,
`event_status`, `features{}`, `source_record_id`, `label` (null if unknown).

Practical notes that keep it honest:

- `event_id` is a deterministic hash of `(source, source_record_id)` so re-ingestion is
  idempotent; `source_record_id` keeps the pointer back to the raw row.
- `label` null means unknown, and unknown is never coerced to benign when training.
- `features{}` is dataset-specific by design; shared keys get typed, the rest stay namespaced
  (for example `cic.flow_duration`) so two datasets cannot silently collide.

### 13. Splits

Training, validation, test, **cross-dataset test**, **unknown-attack test**. Chronological and
group-aware splits to stop leakage; the held-out attack family is excluded from model selection.

| Split | Built by | Never used for |
|---|---|---|
| Train | Time-ordered prefix | Threshold choice on the final test |
| Validation | Following window | Reporting |
| Test | Held-out final window | Anything but reporting |
| Cross-dataset | A different dataset, same schema | Tuning of any kind |
| Unknown-attack | Held-out family, excluded everywhere above | Model selection |

### 14. The ten experiments

| ID | Experiment | Measure | Protocol note |
|---|---|---|---|
| EXP01 | Traditional ML baseline | F1, precision, recall | Same splits for RF and XGBoost, several seeds |
| EXP02 | Anomaly detection | False-positive rate | Calibrate thresholds on validation only |
| EXP03 | Temporal modelling | Detection delay | Report delay in events and in seconds |
| EXP04 | Multi-source correlation | Gain over isolated sources | Ablate each source, not just all-or-nothing |
| EXP05 | NLP threat matching | Retrieval relevance | Fixed corpus snapshot with a date |
| EXP06 | Evidence-grounded explanation | Evidence correctness | Blind human/LLM judge, with a no-retrieval control |
| EXP07 | Response policy evaluation | Unsafe action rate | Count blocked-by-policy actions that would have been harmful |
| EXP08 | Recovery verification | Verification accuracy | Ground-truth state from the simulated environment |
| EXP09 | Concept drift | Degradation and recovery | Inject drift at a known point; measure before/after |
| EXP10 | Integrated system | End-to-end effectiveness and cost | Wall clock and peak memory per incident, not just accuracy |

**Ablations** remove one part at a time: temporal correlation, NLP intelligence, uncertainty,
policy constraints, recovery verification. Each ablation maps to one hypothesis, so a null
ablation is a finding rather than a failure.

**Robustness tests:** class imbalance, noisy logs, missing sources, delayed events, misleading
threat text, out-of-distribution data, poisoned candidate training samples, incomplete recovery.

**Fairness:** identical splits, preprocessing and windows for every model. Report several random
seeds, confidence intervals and per-class metrics — not a single best run.

**Baselines:** rule-based detection, Random Forest, XGBoost, Isolation Forest, a temporal
Transformer, and the full framework. Part IV adds three published 2025 to 2026 systems that
should join this list.

**Metrics:** precision, recall, F1, false-positive rate, detection latency, lead time,
cross-dataset performance, unsafe response rate, recovery verification accuracy, resource use.

---

## Part IV — Step by step

The 16-week schedule in Appendix A, turned into steps with a checkable artefact each. The
weeks are targets; the artefact is the gate. S1 can start as a light weekly slice now; S2 to S6
run after SKYLAR Phase 12.

### 15. S1 — Research foundation (weeks 1 to 2)

Needs no compute and no RAM, so it can run alongside SKYLAR Phase 5.

1. **Workspace.** Create `01_Research_Papers` through `11_Final_Documentation`. Put the
   literature matrix template and the search-log CSV in place first, before any reading.
   *Check:* every folder has a one-line purpose file, and the matrix opens with the fourteen
   agreed columns.
2. **Search log.** For each database (Google Scholar, ACM DL, IEEE Xplore, SpringerLink,
   ScienceDirect, arXiv, USENIX) record: database, **exact query string**, date, result count,
   screening decision, reason. Six themes: predictive/early detection; multi-source
   correlation; NLP threat intelligence with evidence grounding; policy-constrained response;
   recovery verification; drift, robustness and poisoning.
   *Check:* a second person could reproduce the paper set from the log alone.
3. **Collect 50 to 70 sources, 2021 to 2026.** Exclude duplicates, unsupported claims,
   marketing. Start from the verified anchors in Part V, not from a blank search.
   *Check:* the count is met per theme, and no theme is accidentally empty.
4. **Read and compare.** Fill the matrix: Paper_ID, Title, Authors, Year, Type, Problem, Method,
   Model, Dataset, Metrics, Results, Limitations, Gap, Relevance, DOI.
   *Check:* every row has a limitation you could quote.
5. **Validate the gap.** For each of N1 to N4, name the closest published work and write one
   sentence on what is left. Part V already does this for the five known anchors; re-do it for
   everything collected.
   *Check:* each contribution has a named competitor and a narrowed statement.
6. **Dataset feasibility.** Download one file from each candidate dataset, confirm the licence,
   confirm the size against `D:\Datasets`, and record the access procedure (S3 sync, email
   request, Kaggle token).
   *Check:* a table of dataset × licence × access method × size, with at least one dataset per
   module that needs one.
7. **Maths and methodology.** Write the risk, response and recovery definitions with the
   weights declared as validation-time choices. Write the split scheme and the ablation list.
   *Check:* each formula has a symbol table and a stated trap.
8. **Freeze the proposal.** Version the protocol and stop editing it until S6.
   *Check:* the protocol has a version string and a date, and S6 reports against that version.

### 16. S2 — Data engineering (weeks 3 to 4)

1. **Ingestion adapters, one dataset at a time.** Start with one network set and one host set.
   Each adapter emits the common schema and nothing else.
   *Check:* re-running an adapter on the same file produces byte-identical output (sort keys
   and fix float formatting), and a schema validator rejects a record without provenance.
2. **Feature engineering.** Shared temporal features (window counts, inter-arrival, cyclical time)
   plus namespaced dataset features. No absolute timestamps in model inputs.
   *Check:* the feature list is versioned and a model can be trained from it alone.
3. **Splits and leakage audit.** Build the five splits; run a duplicate/near-duplicate detector
   across train and test.
   *Check:* zero exact duplicates across the boundary, and the report shows the overlap count
   before and after deduplication.
4. **Label hygiene.** Unknown stays null; conflicting labels across sources are recorded, not
   merged.
   *Check:* a counts table per dataset per label, with the null bucket visible.
5. **Baseline reproducibility.** RF, XGBoost, Isolation Forest on the frozen splits.
   *Check:* EXP01 and EXP02 numbers are in the experiment log with seeds and intervals.

### 17. S3 — Model development (weeks 5 to 8)

1. **Behaviour model (M03).** Autoencoder and Isolation Forest, calibrated.
   *Check:* reliability of the calibrated score; FPR at the operating point reported on
   validation and confirmed on test.
2. **Detection model (M04).** RF/XGBoost first, a temporal Transformer second. Keep the first as
   the honest baseline for the second.
   *Check:* unknown-family result reported separately from overall result.
3. **Event graph and correlation (M05).** Define the edge types, build the graph, train GraphSAGE
   for link prediction and incident grouping.
   *Check:* EXP04 shows a gain over the best single-source detector, with each source ablated.
4. **NLP layer (M06).** Sentence-BERT retrieval over a pinned ATT&CK + report corpus, NER for
   entities, technique mapping with source spans.
   *Check:* every extracted indicator points to a span; EXP05 relevance is measured against a
   frozen corpus date.
5. **Risk and uncertainty (M07).** Fuse the four signals, calibrate, and implement abstention.
   *Check:* the abstention band is characterised, and no weight was fitted on test data.
6. **Drift baseline (M10 start).** Establish the drift detector and the retention test now, so
   EXP09 is not invented at the end.
   *Check:* an injected drift point is detected and the degradation is measured.

### 18. S4 — Intelligence and defence integration (weeks 9 to 11)

1. **Attach intelligence to incidents.** Techniques from ATT&CK, exploited status from KEV, CVE
   context from NVD — all cached with a snapshot date.
   *Check:* an incident can be read end to end with its evidence list.
2. **Response policy engine (M08).** Encode the allow-list, the preconditions and the simulation
   step. Policy filters before scoring.
   *Check:* a forbidden action is impossible to emit, proven by a test that tries.
3. **Explanation surface (EXP06).** Generate the evidence-grounded explanation and score it with
   a blind judge against a no-retrieval control.
   *Check:* evidence-correctness numbers, plus the examples that failed.
4. **Security tests.** Prompt-injection attempts inside report text, poisoned candidate samples,
   malformed events.
   *Check:* injected instructions in a report change no decision, and the test proves it.

### 19. S5 — Java platform and recovery (weeks 12 to 14)

1. **Spring Boot skeleton.** Controllers for threat, incident, intelligence and recovery;
   services; DTOs; audit writer. Integration client to the Python API only.
   *Check:* the platform starts, serves one incident from the Python side, and every response
   action writes an audit row.
2. **Database and entities.** The fourteen tables from Appendix A, with the audit record holding
   identity, approval, policy version, action, outcome and verification result.
   *Check:* a response action cannot be committed without its audit record.
3. **Recovery verification (M09).** Implement integrity, containment, access-restored and
   monitoring-health checks; mandatory set gates the verdict.
   *Check:* EXP08 against a simulated environment, including a case where the average is high
   but one mandatory check fails and the verdict must be "not recovered".
4. **Dashboard.** Incident list, evidence view, proposal and approval state, recovery panel.
   *Check:* the read-only rule holds — nothing on the dashboard can execute an action.

### 20. S6 — Evaluation and publication (weeks 15 to 16)

1. **Run EXP01 to EXP10 under the frozen protocol.** No protocol edits after seeing results;
   if one is needed, version it and re-run rather than patching the report.
2. **Ablations and robustness.** One table per ablation, one per robustness axis.
3. **Reproducibility package.** Environment file, pinned dataset versions, seeds, scripts, and
   a README that a stranger can follow.
4. **Write.** Paper 1 (detection), paper 2 (intelligence and response), paper 3 (recovery). Each
   needs its own question, contribution and evidence — a three-in-one paper satisfies none.
5. **Demonstrate.** One scripted scenario, one simulated incident, one verification verdict.

**Gate for each stage:** the artefact exists, the check passed, and the number is in the
journal. If a check cannot run (no Colab quota, no download access), write that down as a
limitation instead of ticking the step.

---

## Part V — Internet research (checked 30 November 2026)

the specification says of its own five literature anchors: *"I have not checked these papers or links."*
This part checks them. It is deliberately blunt, because the value here is knowing which
default claim to drop before writing a proposal around it.

### 21. The five anchors, checked

| Anchor as written in Appendix A | What actually exists | Consequence |
|---|---|---|
| "A systematic review of generative and agentic AI for intrusion detection" | Deng, Torim, Ben Yahia, Bahsi, *Generative AI in Intrusion Detection Systems for Internet of Things: A Systematic Literature Review*, IEEE Open Journal of the Communications Society, vol. 6, 23 May 2025 (open access). An LLM-in-NIDS survey also exists (arXiv:2510.23313). "Agentic" appears mainly as a section in a 2025 GNN/Transformer/RL review (Electronics 14(21):4163). | Cite the IoT-focused SLR for GenAI, and the LLM survey for LLM-in-NIDS. Do not describe the literature as an "agentic AI" review unless you find one that is. |
| "A hybrid graph-network and language-model framework for correlating incidents" | Verified: *A Hybrid GNN-LLM Framework for Correlating Cybersecurity Alerts*, IEEE, 4 Dec 2025. Builds an alert graph with hybrid node features fusing structured data and semantic embeddings, trains GraphSAGE for link prediction, uses an LLM to explain correlated alerts. | This is close to M05 + part of M06 at **alert** level. N1 and N2 must be reworded (section 24). |
| "NIDS-β: explainable language-model contextual intrusion resilience" | Verified: Saidi, F., *NIDS-β\*: an explainable large language based framework for contextual intrusion resilience in network security*, Frontiers in Artificial Intelligence 9, 16 Mar 2026, doi 10.3389/frai.2026.1746661 (open access, PMC13033669). Combines transformer semantic embeddings with statistical flow features, explains with attention and SHAP; reports 98.6% and 97.8% accuracy on CIC-IDS2018. | A direct baseline and a data-overlap risk: it uses the dataset we plan to use. It is not a drift paper, so do not cite it for RQ6. |
| "A dynamic explainable intrusion detection framework with alert prioritisation" | Verified: *A dynamic explainable AI framework for real-time intrusion detection and automated alert prioritization in security operation centers*, Scientific Reports, 24 Sep 2026. XGBoost backbone, inference-time SHAP and LIME, an explanation-aware prioritisation layer; evaluated on a 60,900-flow CICIoT2023 subset (8 classes) and a 60,889-flow UNSW-NB15 subset (10 classes); 94.05% accuracy, 88.49% macro F1 at 1.29% FPR on CICIoT2023; the prioritisation layer removed roughly half the residual false positives at a recall cost. | Not just an anchor — a **reusable protocol** with published numbers on two of our datasets. Treat its tables as the comparison point for EXP05 and the alert-prioritisation half of M07. |
| "A drift-aware continual behavioural detection paper" | Several, not one: *Continual Learning for Intrusion Detection Under Evolving Network Threats* (Future Internet 17(10):456, 4 Oct 2025, doi 10.3390/fi17100456 — DP-Means memory, multi-level distillation, meta-learned reweighting); SSF, *Continual Learning with Strategic Selection and Forgetting for NIDS* (arXiv:2412.16264, code released); HDDAF (Int. J. Information Security, 2 Sep 2025, doi 10.1007/s10207-025-01118-9 — Hoeffding drift detection, adversarial training, incremental updates, >99% macro F1 on CIC-IDS2017). | Pick one as the RQ6 baseline and say which. Cite HDDAF's 99% figure as evidence that CIC-IDS2017 is saturated, not as a target to beat. |

### 22. Systems that should join the baseline list

Found while checking the anchors; each one overlaps a module closely enough that ignoring it
would be a review gap.

| Work | Overlap | How to use it |
|---|---|---|
| eX-NIDS (arXiv:2507.16241; journal version in Computers and Electrical Engineering, 2026) | LLM explanation of NIDS alerts with CTI-augmented prompts; evaluates Llama 3 and GPT-4 on explanation correctness, factual consistency, feature consistency | Its three explanation metrics are better than a hand-rolled "evidence correctness"; borrow them for EXP06 |
| XG-NID (Expert Systems with Applications, 2025) | Heterogeneous GNN fusing flow and packet data, plus LLM insight; ships GNN4ID for traffic-to-graph conversion | Compare against M05's graph; its flow+packet fusion is a stronger N1 than ours on network data alone |
| NEXUS-IDS (Internet of Things, 2026, doi 10.1016/j.iot.2026.102010) | Flow-node GNN with GraphLIME structural attributions plus LLM semantic explanation for IoT | Direct competitor on the M05+M06 explanation combination in IoT |
| Explainable AI and few-shot prompting in an LLM-based agent for NIDS (Cluster Computing, 2026, doi 10.1007/s10586-026-06484-0) | CNN binary detector, LIME, LLM agent for analyst-facing justification on CSE-CIC-IDS2018 (94.94% accuracy, 97% label agreement) | A cheap, strong EXP06 control: an LLM given only LIME output |
| *Closed-Loop Containment Assurance in Public Clouds* (preprint, 17 Nov 2026, Europe PMC PPR1369344) | Containment reported successful on acknowledgement; measured falsely reported in 75.6% of incidents with a security group alone, 34.0% with ACLs added, 5.75% with verification but no enforcer selection; the full loop reached 0.12% | **The most important find.** It is N4's thesis, already published, in cloud environments. Read it before writing the novelty statement (section 24) |
| *Continual Learning for Intrusion Detection Under Evolving Network Threats* (Future Internet 2025) | Memory replay, distillation, class reweighting under drift | The RQ6 baseline if we want a 2025 comparison |
| *Generative Active Adaptation for Drifting and Imbalanced NIDS* (arXiv:2503.03022) | Label-efficient adaptation; raises overall F1 from 0.60 to 0.86 on CIC-IDS2018, and rare-attack F1 from near zero to 0.30 to 0.71 | Useful for the class-imbalance robustness axis and for what "rare attack" results look like when reported honestly |
| *Network Intrusion Detection: Evolution from Conventional Approaches to LLM Collaboration and Emerging Risks* (arXiv:2510.23313) | Survey incl. LLM-in-NIDS and emerging risks | Free related-work scaffold; check its reference list before finalising S1 |

### 23. Standards to pin, and why each is load-bearing

| Source | Why it matters to this research |
|---|---|
| NIST SP 800-61r3, *Incident Response Recommendations and Considerations for Cybersecurity Risk Management: A CSF 2.0 Community Profile* (April 2025) | Gives the vocabulary for M08/M09. `RC.RP` (recovery plan execution) requires verifying the integrity of recovered assets and declaring the end of recovery; `RC.RP-03` requires verifying backups before restoring; `RC.RP-04` requires confirming successful restoration with system owners. That is the mandatory-check idea in `V`, with an authority behind it. |
| NIST SP 800-184, *Guide for Cybersecurity Event Recovery* (Dec 2016) | Section 3.1 is "validating recovery capabilities" — the same question as RQ5, from the process side. Cite it to show the problem is recognised, then show the measurement gap. |
| MITRE ATT&CK, STIX 2.1 (attack-stix-data; ATT&CK spec 3.3.0) | The technique vocabulary for M06 and RO5. Pin a release and a date; ATT&CK changes quarterly. |
| CISA KEV (CSV/JSON + schema, weekday updates) | The exploited-in-the-wild signal that turns a CVE mention into a priority. Snapshot with a date. |
| NIST NVD CVE API 2.0 | CVE context; cache locally and respect rate limits. |

Use `stix2` or `mitreattack-python` rather than hand-parsing STIX.

### 24. N1 to N4 after the literature

Each claim, squeezed until it is only what is left. These are the replacement wordings to put
in the proposal; the originals in Appendix A are not wrong, they are just too wide.

- **N1.** Not "fuse and correlate with a graph and an LLM" — that is published at alert level, and
  flow+packet GNN fusion is stronger on network data. What remains: **heterogeneous fusion
  across host, identity and network events into one incident model, with the same schema and
  the same split discipline, and a measured cross-source gain (EXP04).** The claim is the
  cross-source measurement, not the architecture.
- **N2.** Not "explain with an LLM" — eX-NIDS, NIDS-β\*, NEXUS-IDS and the Hybrid GNN-LLM paper all
  do a version of it. What remains: **every statement in an incident report traceable to an
  event id or a technique id, with evidence correctness measured blind against a
  no-retrieval control.** Traceability as an enforced property, not as prompt style.
- **N3.** Policy before score, plus abstention on uncertainty, is still comparatively thin in the
  published systems above, which stop at alerts and explanations. Keep this claim, but prove
  it with the EXP07 ablation: unsafe-action rate with and without the policy filter and the
  uncertainty term.
- **N4.** Narrowed hard by the Nov 2026 containment preprint. What remains: **recovery
  verification for host and identity state after a simulated response, scored with mandatory
  checks rather than a weighted average, with EXP08 measuring agreement against a known
  simulated ground truth.** Cite the containment paper as the closest work and position this as
  the multi-check, post-response case rather than the cloud-isolation case.

### 25. What was not verified

Say so in the proposal rather than assuming:

- **Foundational method citations** (GraphSAGE, Sentence-BERT, Isolation Forest, XGBoost,
  Transformer, SHAP, LIME) are standard, but confirm each reference during S1 before it goes in
  a bibliography.
- **ISO/IEC 27035** (incident management) and **ISO/IEC 27037** (evidence handling) were not
  opened this session. Look them up before citing them for M08 audit requirements.
- **The Engelen et al. CICIDS2017 dataset troubleshooting study** is referenced above as the
  usual source for CIC-IDS2017 flaws. Confirm the exact title and venue in S1.
- **EMBER's licence.** The repository ships `LICENSE.txt` and a `licenses/` folder; the Kaggle
  mirror declares CC BY-NC-SA 4.0. Read the file in the repo before publishing anything derived
  from it.
- **ADFA-LD's official download.** The original CloudStor link is dead according to the COMIDDS
  entry; the UNSW page still describes the data. Record which mirror was actually used.
- **KEV entry count.** It was about 1,800 on 30 Nov 2026 and changes on weekdays; cite the feed
  date, never the count.
- **Any claim of protection** for a specific OS, cloud or IoT platform. Appendix A forbids it
  before testing, and nothing in this session changes that.

---

## Part VI — What gets built, what can go wrong, what gets shipped

### 26. The engineering target

**Python side** (`modules/sentinelmind/ai/`): `configs/` (data, model, training, risk policy),
`src/sentinelmind/` with `ingestion, normalization, feature_engineering, detection, anomaly,
temporal, graph, nlp, intelligence, risk, response, recovery, adaptation, evaluation`, plus
`api/` (FastAPI), `experiments/`, `notebooks/`, `tests/` (unit, integration, security),
`models/`, `reports/`. Data folders `raw, interim, processed, external` live outside Git.

**Java side** (`modules/sentinelmind/platform/`): Spring Boot with controllers (threat,
incident, intelligence, recovery), services (detection, risk, intelligence, response, recovery),
security (authentication, authorization, policy engine), integration clients to the Python API
and threat feeds, entities, repositories, DTOs, audit.

**Tables:** `users`, `devices`, `security_events`, `threat_indicators`, `incidents`,
`incident_evidence`, `model_versions`, `risk_assessments`, `response_proposals`,
`response_approvals`, `response_audit`, `recovery_checks`, `model_feedback`, `drift_reports`.
Every response action has an audit record with identity, approval, policy version, action,
outcome and verification result.

**Two ports, one heavy workload at a time:** `ai_api` on 8710 and `platform` on 8711, both marked
`heavy: true` in the manifest. Only one runs at a time on this laptop; that is a rule, not a
preference.

**Not in the target:** live privileged monitoring, real response actions, any network host
(`allowed_hosts: []`), and any dependency that lets the module read the vault or the core
database.

### 27. Risks and mitigations

| Risk | Mitigation | Early warning sign |
|---|---|---|
| Heterogeneous dataset formats | Common schema plus one adapter per source | An adapter needs a schema exception |
| Leakage across splits | Chronological, group-aware splits; duplicate audit | Test scores far above cross-dataset scores |
| Class imbalance | Class-aware evaluation, per-class reporting | Macro F1 hidden behind accuracy |
| Poor generalisation | Cross-dataset and unknown-family tests | Only one dataset appears in the results table |
| Hallucinated intelligence | Retrieval with provenance; no claim without a span | Explanations with no cited event id |
| False-positive responses | Calibration, uncertainty, approval gate | Abstention rate near zero on ambiguous cases |
| Unsafe actions | Simulation only, strict allow-list, policy before score | Any path where score alone selects an action |
| Drift | Monitoring, validated offline updates | Silent quality drop between runs |
| Poisoned feedback | Candidate models validated before adoption; poisoned-sample robustness test | A candidate improves test but degrades old classes |
| Limited Colab | Small experiments first, local for the rest | A notebook that cannot finish in the free tier |
| Scope creep | One module at a time, one experiment per question | A module with no experiment attached |

### 28. Deliverables

Trained models; a curated multi-source dataset; Python code; a Java application and dashboard; a
simulated response engine; a recovery verification module; experiment results; a paper and a
report; a demonstration.

### 29. The three papers (an ambition, not a promise)

1. Multi-source temporal AI for predictive threat detection.
2. Evidence-grounded NLP and policy-constrained response.
3. Closed-loop recovery and security verification.

Each needs its own question, contribution and evidence. Given section 24, paper 3 has the
strongest remaining gap and paper 1 the most crowded field — worth knowing before committing
effort.

### 30. Open decisions to settle in S1

| Decision | Options | Why it cannot wait |
|---|---|---|
| Primary dataset pair | CIC-IDS2017 + LANL, or CSE-CIC-IDS2018 + BETH | Determines every later split and the cross-dataset test |
| RQ6 baseline | Future Internet 2025 framework, or SSF, or HDDAF | Three different drift setups; pick one or the comparison is unfair |
| LLM for explanations | Local small model, or hosted | Local keeps the egress rule and the licence story clean; hosted is faster and better |
| Explanation metric | eX-NIDS's three metrics, or DEF-style prioritisation effect | Decides what EXP06 actually reports |
| Graph scope | Event graph only, or event + alert graph | Affects M05's whole design and the comparison with the Hybrid GNN-LLM paper |

### 31. Glossary

| Term | Meaning here |
|---|---|
| Event | One normalised record in the common schema |
| Incident | A set of events judged related, with evidence and a risk |
| Evidence | A pointer from a claim to an event id or a technique id |
| Mandatory check | A recovery check that must pass for the verdict to be "recovered" |
| Abstain | Return "investigate" instead of a response |
| Mock-only | Every response action is simulated; nothing touches a real system |
| Cross-dataset test | Reporting on a dataset never used for tuning |
| Unknown-attack test | Reporting on an attack family excluded from model selection |

### 32. Keeping this file honest

- the specification owns scope and status; this file owns understanding. If they disagree, the specification
  wins and this file gets corrected.
- Nothing in this file is ticked or counted as done. The ledger stays in the specification Section 16
  and Appendix J.
- When a check fails, the failure is written here next to the step, not deleted. A research log
  that only records successes is not a research log.
- Every claim taken from the internet carries a date. Anything marked "not verified" in section
  25 stays marked until someone opens it.

---

# Part VII — Token economy: fewer tokens, processed faster

Checked **30 November 2026**. Everything numeric below is quoted from the cited source; nothing
is extrapolated unless it says so. Where a number is a vendor's or a blog's own measurement it
is marked as such, because those are not peer reviewed.

### 33. The goal in one page

The goal is not "a smaller model". It is: **fewer units to process, and less work per unit.**
That decomposes into four levers, which the literature keeps separate and which must be
measured separately because they fail differently:

| Lever | What it removes | Best published effect in this check | Where it hurts |
|---|---|---|---|
| 0. Tokenizer | tokens per word | 6.16 vs 4.57 bytes/token for SuperBPE vs BPE; BLT ~50% fewer inference FLOPs than a Llama-3 tokenizer | needs (re)training; multilingual regression |
| 1. Context | tokens that were never needed | 20x prompt compression claimed; 75% length cut at 1.52 points of accuracy | the compressor costs CPU too; dense documents collapse |
| 2. Per-token cost | work per token | 8.2x KV memory efficiency; 2.4x to 6.2x CPU speed from ternary weights | reasoning tasks degrade first |
| 3. Output | tokens generated | 13% to 76% fewer reasoning tokens | accuracy on hard arithmetic |

The governing rule: **the four do not add up.** Two independent results in this check found a
conflict when two levers were stacked (section 37: ShadowKV plus quantisation; section 36:
fixed-ratio pruning on document QA). A pipeline that assumes additivity will report a saving it
does not have.

### 34. The operator's profile, mapped to the levers

The skill list is not decoration: each group maps to at most two levers, and the mapping says
where the next hour is best spent.

| Group from the profile | Lever it unlocks | First thing to do with it |
|---|---|---|
| Transformers from scratch, GPT decoder-only, multi-head attention, causal masking, autodiff | 0, 2 | Read attention cost honestly: prefill is quadratic in prompt length, decode is linear per token but bandwidth-bound |
| BPE, tokenisation, character-level LMs | 0 | Train a domain tokenizer (T4) and count tokens per document; this is the cheapest lever and the least measured |
| PTQ, QAT, pruning, LoRA, PEFT, edge optimisation | 2 | Reproduce a Q4_K_M vs Q8_0 vs ternary trade-off on your own CPU; measure tok/s, not bits |
| Data pipelines, feature engineering, evaluation | all | Build the harness first (T1). Without it every other number is a rumour |
| Model deployment, Docker, CI/CD, Linux, systemd | all | Make the benchmark a scheduled job so results cannot be cherry-picked |
| YOLOv8, object detection, mosaic augmentation, mAP50 | 1 | Token pruning started in vision (ToMe, FastV, PruMerge); the vocabulary transfers, the numbers do not |
| Edge AI, Raspberry Pi, lightweight models, assistants | 2, 3 | The CPU section (39) is your hardware class; most papers use an A100 and their conclusions do not transfer |
| Python, PyTorch, Jupyter, Git, ML APIs | all | Everything above is a notebook plus a CSV plus an honest table |

### 35. Lever 0 — the tokenizer: how many tokens a word costs

This is the only lever that changes the input **before** the model sees it, and it is the one
most often skipped.

- **Compression is the metric.** On a plain-English corpus, byte-pair encoding averages about
  **4.57 bytes per token** and SuperBPE about **6.16**, because SuperBPE allows multi-word
  tokens (*Compute Optimal Tokenization*, arXiv 2605.01188, 4 May 2026). Fewer tokens for the
  same text is directly less prefill work and less KV cache.
- **But cross-whitespace merging is not free.** The same-line comparison in *Benchmarking BPE
  Tokenizers* (MELLM 2026, 27 June 2026) finds SuperBPE matches BPE on English and
  **underperforms by 0.01 to 0.06 bits-per-byte on Hungarian and Mandarin**. A tokenizer tuned
  for English prose is a bet on English prose.
- **Byte-level models are the radical version.** BLT encodes bytes into entropy-sized patches
  and matches token-based models at scale in a FLOP-controlled study up to 8B parameters and
  4T training bytes, with roughly **50% fewer inference FLOPs than Llama 3's tokenizer**
  (ACL 2025, long paper 453; the 50% figure is restated in *Equity with Efficiency*, EMNLP
  2026, 20 October 2026). This is a research direction, not a weekend change: it needs
  pretraining.
- **Fairness and cost are the same axis.** Modular per-language tokenizers reach **0.21 to 0.27
  tokens per character** where Gemma-3 needs 0.31 to 0.48, and open tokenizers inflate some
  low-resource languages by up to **9.1x** (EMNLP 2026 findings 1019, 20 October 2026).
  Sequence length is what the tokenizer controls; vocabulary size mostly costs RAM in the
  embedding table.

For SKYLAR the practical question is narrow and testable: **how many tokens does your own
corpus cost?** Code, logs, notes and email are not English prose, and no published table
answers it for your files.

### 36. Lever 1 — fewer tokens going in

Four families, in ascending order of how much they change the text.

**(a) Selection — send less of the source.** This is the specification section 5.5 (the graph
sub-map), and it is the only lever that needs no model at all. One measured warning: byte-exact
deduplication of retrieved chunks removes only **0.16% of a corpus and 0.07% per query** on
BeIR (*Byte-Exact Deduplication in RAG*, arXiv 2605.09611, 10 May 2026). Deduplication is not
where the saving is; **selection** and **compression** are.

**(b) Lexical compression — delete tokens from the prompt.** LLMLingua and its successors score
tokens by self-information with a small model and drop the predictable ones; the survey (NAACL
2025, long paper 368) reports compression ratios **up to 20x**. The honest counterweight is
*Prompt Compression in the Wild* (Springer, 2026): end-to-end speed-up reaches **about 18%**,
but only when prompt length, compression ratio and hardware are well matched — outside that
window **the compressor costs more than it saves**. It also reports that compression can free
enough memory to move a workload off a datacenter GPU at a cost of **0.3 s** of extra latency.

**(c) Learned merging — fuse tokens instead of deleting them.** *K-Token Merging* (EMNLP 2026,
main 19, 20 October 2026) puts a lightweight encoder over every block of K tokens:

| K | Length reduction | Accuracy |
|---|---|---|
| 2 | 50.0% | 99.79 ± 0.22 |
| 3 | 66.7% | 98.73 ± 0.55 |
| 4 | 75.0% | 98.46 ± 0.30 |
| LLMLingua-2 (for comparison) | 27.0% | 82.17 |

That gap is the interesting part: at similar compression, a learned merge kept far more
accuracy than lexical deletion. It costs a trained encoder, which is why it is not a flag.

**(d) Pruning inside the model — the vision lineage.** Because the operator knows YOLO and
vision pipelines, this is the nearest literature: ToMe merges visual tokens, FastV drops them
after layer 2. Current results: **HiPrune** keeps 99.3% of accuracy with one third of the
tokens and 58.7% fewer FLOPs (ACL 2026 findings 162); **VisionTrim** keeps 99.9% of performance
with 22.2% of visual tokens (ICLR 2026); **SieveServe** compresses pruning-robust requests by
3.2x and cuts P90 TTFT by 5.4x (EMNLP 2026, main 648).

Two cautions that matter more than the wins:

- **FLOPs are not latency.** At identical token counts, one method measured 2.8% more FLOPs and
  **26.8% more latency** than another (*Token Pruning in MLLMs: Are We Solving the Right
  Problem?*, ACL 2025 findings 802). Report wall-clock.
- **Fixed ratios collapse on dense input.** At 33% of visual tokens, POPE-style benchmarks hold
  at 94 to 98% of baseline while DocVQA fell from **94.9 to 77.9** with FastV (SieveServe). The
  ratio must depend on the content, not on a constant.

### 37. Lever 2 — cheaper per token

**(a) KV cache: evict, quantise, or restructure.** The cache is what makes long context
expensive, and it grows with every token.

| Method | Claim from the source | Source |
|---|---|---|
| SnapKV | 3.6x generation speed, 8.2x memory efficiency at 16K; 380K context on one A100-80GB | NeurIPS 2024 |
| PyramidKV | matches full cache with 12% of it; 0.7% still +20.5 on TREC; 128 entries give 100.0 on needle-in-a-haystack for Llama-3-70B | arXiv 2406.02069 |
| ThinKV | near-lossless with under 5% of the cache, up to 5.8x throughput | ICLR 2026 |
| TriAttention | 2.5x throughput and 10.7x less KV memory at a 3,072-token budget, matching full attention on AIME 2025 | NVIDIA Efficient AI blog, 12 June 2026 |
| ShadowKV / SnapKV screening | Full KV 4,615 MB and 180.5 tok/s vs ShadowKV 3,505 MB and 400.1 tok/s on an 8B model, 11,427-token prompts | GroundLM 2026, 30 September 2026 |

The failure mode is specific and important: on **reasoning** tasks at a 128-token budget, full
cache scored **30.71** while H2O scored **25.81** (*Hold Onto That Thought*, arXiv 2512.12008).
Attention-based eviction is the best family for reasoning, and still costs real accuracy at
small budgets. For a chat assistant that is acceptable; for the tutor's maths work it is not,
unless measured.

The same screening paper also found the **conflict**: ShadowKV had the highest throughput alone
but clashed with subsequent quantisation, while PyramidKV and SnapKV stacked cleanly. And a
systems study (MLSys 2025) found sparsity-based methods keep their throughput advantage at long
context while quantisation-based methods lose theirs and can go out of memory at 8,192 tokens.

**(b) Fewer bytes per weight.** This is the operator's PTQ/QAT ground.

- **Ternary works, in a specialised runtime.** bitnet.cpp reports **2.37x to 6.17x on x86** and
  1.37x to 5.07x on ARM versus FP16 with unchanged outputs (ACL 2025, long paper 457;
  arXiv 2410.16144). A public test log on a 2012-era Xeon measured a 2.7B ternary model at
  **6.3 to 6.5 tok/s** against 1.2 tok/s for a 14B Q3 baseline — a small model in a fast format
  beating a big model in a slow one.
- **The ordinary 4-bit path is the realistic baseline.** Measured CPU figures for Q4_K_M: a 4B
  model at **21.5 tok/s**, a 8B at **11.4 to 12.0 tok/s**, a 7B at 2 to 8 tok/s depending on the
  chip (October 2026, third-party bench). Decode at batch 1 is memory-bandwidth-bound, which is
  why bytes-per-weight tracks speed so closely on CPU — and why a *smaller model* usually beats
  a *cleverer decoder* here.

**(c) Fewer layers, or fewer layers for some tokens.** Adaptive compute is real but fragile:

- **GateSkip** (ICLR 2026) learns smooth per-branch gates and saves up to **15% compute at over
  90% of baseline accuracy** on long-form reasoning, and is explicitly compatible with
  quantisation and self-speculative decoding.
- **Router-Tuning** (EMNLP 2025, main 99) reports **21% speed-up for a 0.2% drop** by tuning
  routers only.
- **DiffSkip** (ACL 2025 findings 377) retains **99.0%** when skipping 4 FFN blocks, where naive
  early exit at the same setting fell to 55.0% and lost almost all GSM8K accuracy (67.9 to 2.1).
  Naive layer skipping is the single most dangerous lever in this file.

**(d) Sparsity by architecture.** Mixture-of-experts gives many parameters and few *active*
ones, which is a bandwidth win, not a token win. It is listed for completeness: it changes the
cost of a token, not the number of tokens, and it needs training.

### 38. Lever 3 — fewer tokens coming out

**(a) Generate several tokens per step.** Speculative decoding drafts k tokens with a cheap
model and verifies them in one pass of the target.

| Method | Reported speed-up | Source |
|---|---|---|
| Medusa (multi-head) | 2.2x, up to 2.3 to 2.8x with joint tuning | ICML 2024 |
| EAGLE-3 | up to **6.5x**, about 1.4x over EAGLE-2; 1.38x throughput at batch 64 | NeurIPS 2025 |
| SuffixDecoding (no draft model) | up to **5.3x** on agentic SQL, 2.5x on SWE-Bench | arXiv 2411.04975 |
| DART | 6.8x lower drafting latency than EAGLE-3 at similar acceptance | EMNLP 2026, main 492 |

**(b) The caveats decide whether it works for you.**

- Speed-up shrinks as batching grows: EAGLE on Llama-3.1-8B went from **1.73x at batch 1 to
  1.21x at batch 128** (MLSys 2026, *Speculative Decoding: Performance or Illusion?*). The
  advantage is largest when the machine is memory-bound — which is the single-user CPU case.
- But CPU results genuinely disagree. One measured run: a 3B target on CPU went from **12.9 to
  22.1 tok/s** (2.03x on maths), while a 7B target on a consumer GPU *regressed* to 0.95x
  (June 2026, third-party). Another: a 4B target with a 0.8B draft was **1.48x slower** (May
  2026, third-party). A peer-reviewed CPU study reports 2.72x with quantised drafts
  (arXiv 2503.13565, *ML-SpecQD*).
- So the honest statement is: **speculative decoding on CPU is a measurement, not a setting.**
  The break-even depends on the draft/target size ratio and on how predictable the output is.

**(c) Write fewer tokens on purpose.** This is free and badly under-used:

| Technique | Token effect | Accuracy effect | Source |
|---|---|---|---|
| Chain of Draft (5-word steps) | 190 to 14 tokens on one task (7.6%) | rose 93.2 to 97.3 on that task; **−4 points on GSM8K** at −80% tokens | 2024/2025 write-ups |
| TALE-EP (budget estimate in prompt) | −67% output tokens on average | under 3 points; GSM8K rose 81.35 to 84.46 | arXiv 2412.18547 |
| NOWAIT (drop "wait" hedging) | −13% to −31% | within ±2 points | EMNLP 2025 findings 394 |
| Batch prompting | **−76%** reasoning tokens (2,950 to 710) | preserved or improved | arXiv 2511.04108 |
| CONCISON (concision controller) | −16% to −44% per model family, up to −62% | within ±1 point on 18 models | AACL 2026, long 268 |
| DECS (RL-trained) | −57% reasoning length | **+2.48 points** pass@1 | ICLR 2026 |

The pattern across six papers: **shortening output helps easy tasks and costs accuracy on hard
arithmetic.** The task type, not the model, is the variable to test first.

### 39. The CPU reality check

Most of the literature above runs on one or more A100s at batch sizes a personal assistant never
sees. Four numbers that transfer to a laptop:

| Fact | Number | Consequence |
|---|---|---|
| CPU decode is bandwidth-bound at batch 1 | 4B Q4_K_M ≈ 21.5 tok/s; 8B ≈ 11.4 | Fewer bytes and fewer tokens both help; cleverer attention helps less |
| Prompt processing is much faster than generation | 142 tok/s prefill vs 21.5 tok/s generation on the same 4B model | A long prompt costs less than a long reply, but it is not free |
| Ternary in a specialised runtime | 2.37x to 6.17x on x86 vs FP16 | The format, not just the bit width, is what pays |
| Speculation is not automatic | 2.03x on one CPU run, 0.68x on another | Must be measured per model pair |

### 40. What nobody in this check has measured

These are gaps in the **checked** literature, not proofs that nobody has tried. Each is small
enough for one person with a laptop, which is why they are listed.

| # | Gap | Why it is open | Cheapest test |
|---|---|---|---|
| G1 | Prompt compression measured **end-to-end on CPU-only small models** | The break-even study is GPU-oriented; on CPU the compressor's own forward pass is expensive relative to the target | 3B target, LLMLingua-2 compressor, 3 prompt lengths, wall-clock only |
| G2 | **Training-free** token merging for GGUF/llama.cpp models | K-Token Merging trains an encoder; no CPU/GGUF path was found | Apply block averaging at the embedding layer of a small model and measure |
| G3 | KV eviction on **models under 1B** | Nearly every KV paper evaluates 7B and up | Two budgets on the smallest model you use, chat vs reasoning |
| G4 | **Stacking order** of the four levers | Only pairwise conflicts are published (ShadowKV x quantisation) | Factorial A/B: 2x2x2 with the harness from T1 |
| G5 | Tokenizer cost for **log and telemetry corpora** | Tokenizer papers use prose and code; security logs are different | Train BPE on your own log lines, report tokens per event |
| G6 | **Graph retrieval vs prompt compression** at equal token budget | No head-to-head found | Same budget, same questions, two pipelines |
| G7 | Draft-model choice for **CPU speculation on domain text** | Published CPU work uses general drafts | 3 draft/target pairs x 3 task types, record acceptance |
| G8 | Byte/char-level **tiny** models as intent routers | BLT is a pretraining result at 8B | A 10M-parameter char model for routing only |
| G9 | Reasoning budgets on **1B to 3B** reasoning models | Budget-forcing work is at 7B and above | 20 maths questions at 3 budgets |
| G10 | **Prefix-cache stability** when the context map changes every turn | Serving docs assume a static prefix | Measure prefill time with a fixed vs changing graph map |

G1, G5 and G6 are the three with the least published coverage and the most direct use to SKYLAR.
G5 is also the only one that overlaps SentinelMind (section 11: the LLM explanation module reads
security events, and nobody reports what those events cost in tokens).

### 41. The experiment plan, T1 to T8

Each experiment has one question, one measurement and one pass criterion. Run them in order;
T1 is worthless to skip.

| # | Question | Measurement | Pass criterion | Hours |
|---|---|---|---|---|
| T1 | Can I trust my own numbers? | Tokens in, tokens out, TTFT, tok/s, peak RAM, three repeats | Same prompt varies under 10% | 3 to 5 |
| T2 | What is the baseline curve? | 3B and 7B at Q4_K_M, prompts of 300/1,000/2,000 tokens | Curve recorded, knee identified | 4 to 6 |
| T3 | Does context compression pay **on CPU**? | Raw vs graph-only vs graph+LLMLingua-2 vs graph+summary | One configuration wins on quality **and** wall-clock | 6 to 10 |
| T4 | What does my corpus cost per document? | Tokens per document with the stock tokenizer vs a retrained one | Reduction measured on 50 held-out documents | 5 to 8 |
| T5 | Is cache cutting safe here? | Two KV budgets, chat and reasoning, accuracy and RAM | The budget you ship is named with its accuracy cost | 4 to 6 |
| T6 | How short can replies be? | Reply cap, reasoning budget, structured output | Blind quality score on 20 questions does not drop | 4 to 6 |
| T7 | Does speculation help this CPU? | 3 draft/target pairs x 3 task types, acceptance and tok/s | A break-even point is reported, even if it is "never" | 4 to 6 |
| T8 | Do the winners stack? | Best configuration from T3, T5, T6, T7 together | Combined gain is measured, not added | 4 to 6 |

Total: **34 to 53 hours**, which matches the 30 to 50 estimated in the specification section 22.4.

**What a result is allowed to claim.** "Configuration X gave N% fewer tokens and M% lower
TTFT at equal blind quality on K questions, on this laptop" is a claim. "Token compression
makes local AI 5x faster" is not, and no number in this file supports it.

### 42. Honesty about this part

- Every speed-up above is the **author's** measurement on the **author's** hardware, usually a
datacenter GPU at small batch. None was reproduced here. The two contradictions (CPU
speculation, stacking) are kept in the text rather than averaged away.
- Three sources are vendor or blog measurements, not peer reviewed: the TriAttention figures
  (NVIDIA blog), the CPU speculative-decoding runs (third-party blogs), and the Q4_K_M
  tok/s table (third-party bench). They are labelled where used.
- The gap list in section 40 is a claim about **what this check found**, not about the state of
  the world. Absence of a paper in a search is not absence of the paper.
- No experiment here has been run. the specification's ledger remains the only record of what is done,
  and nothing in Part VII is ticked.

