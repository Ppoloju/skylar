# SentinelMind

AI cyber-defence research framework: detection, response simulation and recovery checks.

- `ai/` — Python research code
- `platform/` — Java Spring Boot application
- `docs/` — literature matrix, search log, proposal and paper drafts
- `research.md` — the research plan behind this module, including the token-economy
  literature (sections 35–42) cited by Part 8 and Appendix A

**State: specified, not built.** `module.yaml` is the manifest the core will read; there is no
runnable code yet. Build order is S1 to S6 after Phase 12 (Section 15.10 and Appendix A of
[`../../idea/README.md`](../../docs/01-idea-and-vision/idea/README.md)).

Rules: mock-only, public or synthetic data only, its own data folder, never the vault or the
core database.
