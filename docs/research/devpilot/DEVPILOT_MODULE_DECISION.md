# DevPilot module decision

Status: **recommendation, awaiting user approval**. DevPilot is not implemented and no repository has been created.

## Question

Part 2 already defines M12 `skylar-module-software-engineering` with repository analysis, code review, quality checks, test proposals, documentation analysis and maintenance reports. DevPilot has 18 overlapping capabilities. Should DevPilot be:

- **A.** the product name/capability of M12;
- **B.** a larger subsystem inside M12 with a defined internal architecture; or
- **C.** a separate repository/module?

## Option comparison

| Criterion | A — name/capability of M12 | B — subsystem inside M12 (recommended) | C — separate repository |
|---|---|---|---|
| Module count | 28 | 28 | 29 modules (+1 repository) |
| Total repositories incl. central | 29 | 29 | 30 |
| Ownership | M12 owns everything DevPilot does | M12 owns DevPilot subsystem; internal boundaries documented | New owner/repository; M12 must drop or shrink overlapping features |
| Dependency order | Low; reuses M12 parsers/API | Low–medium; clean internal component boundaries | Higher; cross-repo analysis needs M12 or duplicates its parsers |
| Duplication risk | Low | Low if components are separated inside one repo | High: repository analysis, docs checks and quality tools would exist in both M12 and DevPilot |
| Maintenance burden | Lowest | Two levels of docs/tests inside one repo, moderate | One more CI pipeline, release, security policy and integration adapter |
| Integration with SKYLAR | One M12 adapter | One M12 adapter; DevPilot capabilities exposed through it | Two adapters; M12 and DevPilot must not call each other in a circle |
| Focus and clarity | Risk that DevPilot is just a label on ordinary code review | Clear product name, requirements, architecture and acceptance criteria inside M12 | Strongest identity for DevPilot, but premature product split |
| Test/evidence independence | M12 tests must separate code-review rules from evidence checks | Internal DevPilot package has its own tests and read-only guard | Separate test suite, but duplicates fixtures/contracts |
| Future flexibility | Could refactor later | Can split later if real independent use appears | Already split, but pays the cost now |
| Fit for solo student | Simple, but may hide DevPilot's larger scope | Best balance of focus and overhead | Adds avoidable repository and release overhead |

## Evidence

1. Part 2's M12 scope already includes repository analysis, code/review analysis, quality checks, test generation proposals, documentation analysis and maintenance reports. DevPilot's required capabilities are a deeper, evidence-driven version of that same domain.
2. DevPilot's first eight capability groups depend on the same code graph, AST, Git and document parsers that M12 needs. A separate repo would duplicate them or create a tight M12–DevPilot dependency.
3. Research on repository intelligence shows useful patterns in Graphify, Code System Graph, Repowise, Limoxel and Emerge. They are small or licence-constrained enough that SKYLAR should implement its own focused subset, not adopt a large product.
4. Research on agent overclaiming supports a strong read-only evidence model. That model can live in M12's internal architecture without a new repository.
5. The project's main stated difficulty is tracking work across repositories and coding-agent sessions. That is a capability problem inside M12, not evidence that M12 and DevPilot need separate deployment lifecycles.
6. The repository count is already high (28 module repositories). Adding a 29th module today increases CI, release, token, security and documentation overhead for one student.

## Recommendation

**Choose Option B.** DevPilot is the named product/subsystem of M12 `skylar-module-software-engineering`.

- M12 remains the repository and module boundary.
- DevPilot has its own requirements, internal packages, docs, evidence model and acceptance tests inside M12.
- M12 exposes DevPilot capabilities through the common contract.
- M12 should not also duplicate DevPilot functionality outside the subsystem.
- No separate `skylar-module-devpilot` repository is proposed now.
- A future split (Option C) requires new evidence: independent users/teams, a need to release DevPilot without M12, or scale that makes one repository unmaintainable. It also needs explicit user approval.

## Boundaries with other modules

| Area | Owner | DevPilot role |
|---|---|---|
| Existing SKYLAR regression suites/evaluation runner | E08 | Reads/collects test evidence; may call E08; does not replace its runner or fixtures |
| Agent traces and reliability metrics | M02 | Reads exported session reports; does not own runtime trace collection |
| Public LLM/prompt benchmarks | M11 | Reports benchmark evidence if present; does not run public model leaderboards |
| Platform security enforcement, auth, audit | E09 | Consumes audit/redaction rules; never weakens gateway controls |
| Vulnerability assessment and compliance scanning | M14 | May call Trivy/Semgrep/Gitleaks adapters read-only; M14 owns vulnerability/compliance findings and reports |
| Cloud/DevOps IaC and deployment analysis | M13 | Checks CI/YAML/docs consistency; M13 owns cloud/IaC configuration findings |
| Agent security testing | M15 | Audits test evidence; M15 owns controlled agent-security scenarios |
| Active model runtime | E03 | Optional local LLM explanation only; no direct central key access |
| Repository source modification | Not DevPilot by default | Read-only. Any patch/commit/merge/deploy needs a separate approved workflow |

## Integration plan

1. Build M12 with a static, offline DevPilot MVP: repository scanner, Git analyser, AST/import graph, test discovery, docs consistency, evidence store and JSON/Markdown report.
2. Verify read-only behaviour, redaction, path safety, evidence levels and stale-test detection.
3. Add optional adapters for already-approved tools: pytest evidence, Semgrep CE, Gitleaks, Trivy. Missing tools yield `unverified`, not pass.
4. Add session-report analysis, cross-repo graph, contract readiness and regression comparison.
5. Add the M12 registry entry/central adapter only after standalone Stage C checks pass. The central UI may show M12/DevPilot reports; the UI talks to the central API, never directly to M12.
6. Do not add write/commit/deploy actions without a later explicit approval decision and a separate security review.

## Decision required

Explicit user approval is required for Option B and for M12 ownership of DevPilot. This document does not mark the decision approved.
