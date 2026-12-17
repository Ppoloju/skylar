# Risk register

Access date: **2026-12-16**. Status: proposed research risk register. Likelihood/impact: Low, Medium, High. No risk is closed by a document; mitigations must be tested in implementation.

| ID | Risk | Category | Likelihood | Impact | Mitigation | Early warning sign |
|---|---|---|---|---|---|---|
| R01 | 28 repositories create too much maintenance/CI/release load for one student | Delivery | High | High | Staged waves; repo template; only Wave 1 early; many modules stay standalone research; no all-at-once build | Multiple half-finished repos, failing CI, stale docs |
| R02 | Scope creep; Part 4 tries to implement too many modules | Delivery | High | High | Approve fixed wave scope; smaller Part 4 subset; gate reviews; ledger only after checks | New module work before Wave 1 passes |
| R03 | Overlapping responsibility between E08/M02/M11, E04/M03, E03/M01, E09/M14/M15, M12/DevPilot | Architecture | Medium | High | Keep ownership table; shared contracts; no duplicate code; integration review | Same feature implemented twice; circular calls |
| R04 | API contract drift or incompatible module versions | Architecture | Medium | High | Freeze contract v1; contract-test fixtures; semver + pinned ranges; version check at registration | Registry rejects capability; field mismatches |
| R05 | Extracting E09/E10 breaks auth, audit, migrations or data | Security / Data | Medium | High | Keep central enforcement/vault authoritative; stage only helpers/ports; regression tests; feature flags; backups | Security regression; migration failure; data mismatch |
| R06 | Local module compromise, token theft or egress bypass | Security | Medium | High | Per-module scoped tokens; loopback auth; default-deny egress; audit; fixed args; no central secrets; OS sandbox later if needed | Unexpected outbound calls; unknown token use; audit gaps |
| R07 | Prompt injection, tool abuse or poisoned memory/document content triggers unsafe action | Security | High | High | Untrusted-text boundary; E07 gate; approval outside model; lethal-trio rule; mock-only security tests; memory quarantine | Unsafe tool request; taint bypass; untrusted content in instructions |
| R08 | Secret leakage in code, logs, reports, fixtures or cloud notebooks | Security | Medium | High | Secret scan; redaction; `.env.example` only; ignore data; no private cloud data; review logs/reports | Gitleaks finding; credential-like string in output |
| R09 | Licence contamination (AGPL, SSPL, Elastic, GPL, split enterprise dirs, Zphisher) | Legal | Medium | High | Licence register; study-only verdicts; no code copy; notices; review before dependency adoption | Dependency with unclear licence added |
| R10 | Hardware limits: 2 cores, 16 GB RAM, no CUDA, heavy models/VMs | Hardware | High | Medium–High | CPU demos; SQLite first; on-demand; one heavy at a time; no Docker default; free cloud GPU for public/synthetic only | Swap/RAM pressure; timeouts; fan/heat; failed Ollama loads |
| R11 | Free-tier quota changes, trial expiry, idle billing or capacity shortage | Cost | Medium | Medium | No dependence on trials/always-on cloud; no card on free accounts; budget alerts if card; stop idle services; re-check docs | Quota exhausted; unexpected trial expiry; idle VM running |
| R12 | Supply-chain attack via dependencies, actions or model downloads | Security | Medium | High | Lock files; pinned actions; secret scan; dependency audit; explicit model checksum; licence review | Unpinned action; unknown model source; audit failure |
| R13 | Benchmark/judge noise or cherry-picked results cause false optimisation claims | Research | High | Medium | Baseline, seeds, repeated judge trials/calibration, paired CIs, pre-declared margins, raw logs | Single-run claim; no baseline; only mean score |
| R14 | SentinelMind scope creeps to live monitoring/response or consumes laptop resources | Security / Scope | Medium | High | Mock-only manifest; public/synthetic data; own folder; no network; heavy on demand; M14 base first | Live target request; real response action; both JVM+Python left running |
| R15 | DevPilot executes untrusted repo code or trusts agent-reported tests | Security / Reliability | Medium | High | Read-only default; no installs/scripts in scan; fixed Git commands; path/symlink guard; test timestamps/diffs; rerun evidence | Agent summary marked verified; network/subprocess from scan |
| R16 | Data loss or incompatible migration during module extraction | Data | Medium | High | Backup/verify; migration parity tests; domain adapters; rollback plan; central DB stays until adapter passes | Missing rows; wrong schema; failed restore |
| R17 | Unresolved approval decisions block Part 4 | Process | Medium | Medium | Explicit decision register; ask for approval in one batch; record changes; do not start early | Work starts without approval; silent assumptions |
| R18 | Repository/activity data or free-tier quotas become stale or identity ambiguous | Research | Medium | Low–Medium | Access-date notes; re-check before decisions; mark ambiguous (Corsair, Hindsight owner); study-only where uncertain | Decision cites star count/quota without source date |
| R19 | Coding-agent completion reports overclaim success (stale/failed/skipped tests) | Reliability | High | Medium | Independent evidence re-run; JUnit/exit code/timestamps; test diff; five-level evidence model in DevPilot | Report says pass but no command/exit evidence |
| R20 | MCP added without consent/token controls | Security | Low (if off) | High | Keep MCP optional/off; explicit consent, validation, no token passthrough, same E07 gate | MCP server reachable by default; broad tool scopes |
| R21 | Tool scanners/adapters produce false confidence or fail silently | Security | Medium | Medium | Optional adapters; record tool version/exit; missing tool = unverified; human review; no "secure" claim from one pass | Tool missing but feature marked passed |
| R22 | Java/Spring Boot or heavy ML optional dependency blocks Windows/free workflow | Hardware / Delivery | Medium | Medium | Keep optional; build on Codespaces/CI; no GPU in CI; CPU fake path; document prerequisites | Required local JVM/GPU appears in default test path |

## Risk ownership and review cadence

- Overall owner: project owner (student).
- Security/licence risks: review before every repository release and before enabling a module.
- Delivery risks: review at every wave gate (Wave 0–4).
- Research/time-sensitive risks: re-check at the start of each part.
- A risk is only closed when evidence shows the mitigation works. Part 3 does not close implementation risks.
