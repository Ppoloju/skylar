# Memory, RAG and knowledge intelligence (Branch E)

Access date: **2026-12-16**. Status: research complete. This validates the ownership rules for E04, E05, M03 and M04. No code was changed.

## 1. Ownership (unchanged from Part 2)

| Data/capability | Owner | What it must not become |
|---|---|---|
| Memory records, scopes, review status, supersession, basic recall | E04 `skylar-module-memory` | A graph database or document store |
| Documents, chunks, page metadata, chunk embeddings, citations | E05 `skylar-module-rag` | Web search or memory-scope owner |
| Entity/relation graph, temporal edges, graph indexes, consolidation experiments | M03 `skylar-module-adaptive-memory` | Canonical memory store or document ingester |
| Multimodal embeddings and cross-modal search | M04 `skylar-module-multimodal` | Owner of E05 document citations |
| Web search, fetch, research cache, claim verification | E11 `skylar-module-research` | Document RAG or memory store |

Rules:
- M03 reads memory records through E04 contracts and chunks through E05 contracts. It stores derived graph indexes and provenance, not a second copy of canonical private memory.
- M04 adds embeddings/indexes keyed to E05 documents; citation display stays with E05/E01.
- No module connects to the central database. The central platform passes only the minimum data per call.
- Memory writes from untrusted content are quarantined or kept as proposals, not silently promoted.

```mermaid
flowchart LR
  E01[E01 Chat] --> E04[E04 Memory]
  E01 --> E05[E05 RAG]
  E04 --> E03[E03 Embedding runtime]
  E05 --> E03
  E04 -->|scoped records via contract| M03[M03 Adaptive memory]
  E05 -->|chunks and citation IDs via contract| M03
  E04 -->|text/records| M04[M04 Multimodal]
  E05 -->|documents/chunks| M04
  M03 -->|graph retrieval results with provenance| E04
  E05 -->|citations remain owned by E05| E01
```

## 2. Retrieval findings

### Hybrid retrieval is useful but needs measurement

SKYLAR already uses BM25 + dense cosine + Reciprocal Rank Fusion (Part 2 and ADR-016). Research shows:
- Hybrid retrieval is not automatically better than its best component. Dense-weighted score interpolation beat RRF on several corpora, but fusion can still rank a relevant document below its own better retriever on a significant share of queries.
- Reranking with a cross-encoder is often the largest quality lever, but it can cost tens of times more runtime than dense retrieval. On a 2-core laptop, reranking every query is not a default.
- Adaptive-k context selection can keep recall while reducing tokens substantially; it is worth testing in M01/E05.
- BM25 still wins on exact numbers, codes and rare terms, which is why SKYLAR's hybrid baseline should stay.

**Recommendation:** keep BM25 + dense + RRF as the existing baseline; add a small retrieval evaluation fixture before changing fusion or adding a reranker. Do not add a vector database on the laptop yet.

Sources:
- Fusion study: http://ieeexplore.ieee.org/document/11738423
- Fusion functions analysis: https://dl.acm.org/doi/full/10.1145/3596512
- Reranking interaction budget study: http://ieeexplore.ieee.org/document/11745966
- Reranking cost/quality study: https://ieeexplore.ieee.org/document/11379254
- Adaptive-k: https://aclanthology.org/2025.emnlp-main.1017.pdf

### Context length does not replace retrieval

Long context degrades before the hard limit: positional effects ("lost in the middle") and input-length degradation are documented across models. Retrieval with a smaller, selected context is often cheaper and more focused, but not always better.

**Recommendation:** choose context by measured quality and token/latency budget. Do not rely on "the model has a big context window" as a memory design.

Sources:
- Lost in the Middle: https://direct.mit.edu/tacl/article/doi/10.1162/tacl_a_00638/119630/Lost-in-the-Middle-How-Language-Models-Use-Long
- Chroma Context Rot: https://www.trychroma.com/research/context-rot

### GraphRAG is a narrow tool, not a default

Research and independent evaluation show GraphRAG helps some multi-hop, global or corpus-level questions, while plain vector/hybrid RAG often wins on single-hop detail queries. Reported GraphRAG gains can shrink or vanish when evaluation controls judge bias and unrelated questions. Microsoft's dynamic community selection reduced global-search token cost substantially while keeping quality, but that is not proof every query needs a graph.

**Recommendation for M03:**
- Build a small SQLite/NetworkX graph prototype first.
- Store nodes/edges with source IDs, extracted time, validity interval, confidence and provenance.
- Compare graph-assisted retrieval against E04/E05 hybrid retrieval on a small fixed question set.
- Route to graph search only for queries/patterns where it measurably helps.
- Do not make Neo4j or FalkorDB a default requirement.

Sources:
- RAG vs GraphRAG systematic study: https://arxiv.org/html/2502.11371
- Microsoft GraphRAG dynamic community selection: https://www.microsoft.com/en-us/research/blog/graphrag-improving-global-search-via-dynamic-community-selection
- GraphRAG critical evaluation: https://arxiv.org/html/2506.06331

## 3. Temporal memory and provenance

Graphiti's bi-temporal model separates when an edge is valid in the world from when the system observed it, and keeps episode provenance. Zep's reported LongMemEval results show a temporal graph using far fewer context tokens than full-context history. These are author-reported benchmarks, not independent proof, but the design pattern is sound.

Hindsight's practical pattern is:
- Isolated memory banks per user/agent/scope.
- Heavy extraction, linking and reranking done at write time.
- Cheap read path with `retain`, `recall`, `reflect`.
- Keep raw facts/episodes and regenerate summaries instead of overwriting them.

**Recommended pattern for E04/M03:**
- Append raw memory events and document chunks; derived summaries and graph edges link back to sources.
- Add observed time and valid time to graph edges. For ordinary memory rows, store created/updated/superseded timestamps now.
- On conflict, keep history and choose the active version by explicit rule, not silent overwrite.
- Every retrieved item carries source ID, scope, timestamp and score.
- Consolidation is idempotent and can be re-run from raw records.

Sources:
- Graphiti repo/docs: https://github.com/getzep/graphiti
- Zep temporal graph paper: https://arxiv.org/html/2501.13956
- LongMemEval: https://proceedings.iclr.cc/paper_files/paper/2025/file/d813d324dbf0598bbdc9c8e79740ed01-Paper-Conference.pdf
- Hindsight: https://github.com/vectorize-io/hindsight

## 4. Graph/database options for this laptop

| Option | Licence/stack | Fit | Recommendation |
|---|---|---|---|
| SQLite relation tables + NetworkX in-process | Python, already available | CPU/memory light; easy backup/test | **Default prototype for M03** |
| Embedded SQLite graph schema | Python/SQLite | No extra service; good for persistence | **Use first** |
| Neo4j | Server/JVM, separate process | RAM-heavy on 16 GB; operational burden | Optional adapter later only |
| FalkorDB | SSPLv1 or AGPLv3; Rust on Valkey/Redis | Needs Valkey/Redis; licence review | Optional adapter later only |
| LightRAG/Cognee embedded options | Python libs | Useful patterns; defaults may be in-memory or licence-gated | Study, do not make hard dependencies |
| Mem0 OSS graph | Apache-2.0 SDK, docs report graph feature limited/platform split | Risk of building on a feature that is not in OSS | Do not rely on it for relationship memory |

No graph server is needed for the first M03 version. Model weights, large datasets and database files stay outside Git.

## 5. Citations and provenance

Citation presence is not citation correctness. Research reports that many generated citations can be unfaithful to the cited source, and that link validity/relevance does not prove factual accuracy.

**Requirements for E05/M03 outputs:**
- Return source ID, document ID, page/section, chunk ID and retrieval score.
- Keep the quoted supporting span when possible.
- Separate "retrieved evidence" from "model claim".
- Evaluate citation correctness and faithfulness on a small labelled fixture, not just link presence.
- Treat retrieved memory/document text as untrusted input. A poisoned memory must not trigger tools or privilege changes.

Sources:
- Correctness is not Faithfulness: https://dl.acm.org/doi/10.1145/3731120.3744592
- Cited but Not Verified: https://arxiv.org/html/2605.06635
- ALCE benchmark: https://arxiv.org/abs/2305.14627

## 6. Integration options studied

| Reference | Useful pattern | Do not copy/adopt blindly |
|---|---|---|
| Hindsight | Isolated banks; retain/recall/reflect; write-time enrichment | Postgres/pgvector and full image RAM; use own lightweight store first |
| Graphiti | Bi-temporal edges; episode provenance; hybrid graph/vector/BM25 | Needs graph backend and structured-output LLM; v1 RC API changes |
| Mem0 | Fact extraction pipeline; memory API | OSS graph limits; self-host needs multiple services; 1k+ open issues |
| Cognee | ECL pipeline; embedded-first adapters | Licence-gated production graph features; frequent dev canaries |
| LightRAG | Entity/relation graph; pluggable stores | In-memory defaults not production; beta |
| Haystack | Components and pipelines | No need to adopt a framework for SKYLAR's small RAG path |
| FalkorDB | Sparse-matrix graph engine | Licence and Valkey/Redis runtime; optional only |

## 7. M03/M04 research experiments

### M03 first experiment set
- **Graph extraction fixture:** 20–50 synthetic notes/documents with known entities and relations.
- **Question set:** single-hop facts, temporal changes ("what was true in March?"), multi-hop relations, conflict/supersession, unanswerable questions.
- **Baselines:** E04 hybrid memory, E05 chunk retrieval, combined; M03 graph-assisted variants.
- **Metrics:** recall@k, citation correctness/faithfulness, token cost, latency, graph edge precision, stale-fact rate.
- **Acceptance:** graph version shows measured gain on the target query classes without degrading single-hop recall beyond a pre-declared margin; provenance complete; consolidation idempotent; no central DB access.

### M04 first experiment set
- Tiny synthetic image/text/audio fixtures with known matches.
- Baselines: text-only retrieval; cross-modal adapter variants with deterministic fake encoder for tests.
- Metrics: recall@k, embedding shape/consistency, missing-modality handling, CPU runtime, peak RAM.
- Acceptance: CPU demo runs on tiny fixtures and CI never downloads a model; E05 owns citation display; modality failure returns a clear error.

## 8. Acceptance criteria for all memory/RAG modules

- E04 scopes and review flow enforced; shared writes remain proposals.
- E05 document/citation ownership preserved; upload limits and unsafe parser handling tested.
- M03 graph records link to E04/E05 source IDs; no duplicate canonical memory.
- M04 returns embeddings/index keys and does not replace E05 citations.
- No module reads the central database or another module's database.
- Retrieval eval fixtures are synthetic/public, versioned and small.
- Untrusted memory/document text stays marked as untrusted through the contract.
- Delete/export hooks cover module-owned indexes and derived data.
- CPU demo passes offline; optional graph server/GPU is not required.

## 9. Limitations

- Several retrieval and GraphRAG results are from 2025–2026 papers not independently reproduced here.
- Vendor benchmarks (Zep, Microsoft GraphRAG) are self-reported.
- Local retrieval quality on SKYLAR's future documents is unknown until measured.
- Non-English and multimodal retrieval are not yet evaluated; M07/M04 own those experiments.
