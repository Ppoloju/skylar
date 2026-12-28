# Pull request and release workflow

**Status:** Proposed PR/release standard for all SKYLAR repositories (central `skylar` + module repos).
**Source documents:** [`CONTRIBUTING.md`](../../../CONTRIBUTING.md) (commit rules), [`docs/architecture/MODULE_VERSIONING_AND_RELEASE_POLICY.md`](../../architecture/MODULE_VERSIONING_AND_RELEASE_POLICY.md), [`docs/architecture/INTEGRATION_AND_RELEASE_STANDARD.md`](../../architecture/INTEGRATION_AND_RELEASE_STANDARD.md), [`idea/part-06-implementation-plan.md`](../../01-idea-and-vision/idea/part-06-implementation-plan.md).
**Date:** 2026-12-16

---

## 1. Branch naming

| Repo type | Pattern | Example |
|---|---|---|
| Central `skylar` | `feat/`, `fix/`, `docs/`, `chore/` + short slug | `feat/module-registry-loader` |
| Module repo | same prefixes | `feat/capability-analysis-run` |
| Wave/task work | include task ID when one exists | `feat/E03-streaming-adapter` |

One branch = one logical change. Long-lived `main` only; no direct pushes to `main`.

## 2. Commit conventions

- Short, specific messages focused on **why**, one or two sentences (`CONTRIBUTING.md`).
- Small commits — one logical change each.
- **No co-author lines, "Generated with" footers, or any AI/attribution trailers.** Messages end at the message itself.
- Commit only when asked; finishing a task is not permission to commit.
- Pre-commit hooks run where configured (gitleaks via `backend/scripts/gitleaks.sh` in `.tools/`).

## 3. Pull request template (required sections)

```markdown
## Summary
<one paragraph: what and why>

## Scope
<files/areas touched; confirmation no out-of-scope changes>

## Contract impact
<none | additive field | schema change | new major — with fixture updates>

## Test evidence
<commands run + exit codes; what was NOT run; evidence labels>

## Security & licence impact
<egress/secrets/auth changes; new deps + licence check; scan results>

## Rollback
<how to revert; feature flag if applicable>

## Checklist
- [ ] Lint/format/typecheck/tests pass locally and in CI
- [ ] Contract kit passes (HTTP modules)
- [ ] No secrets/private data in diff
- [ ] Docs updated (status.md distinguishes implemented vs planned)
- [ ] No AI attribution trailers in commits
```

## 4. Required evidence for merge

| Change type | Minimum evidence |
|---|---|
| Docs-only | Link check; no code claims altered |
| Module code | Layers 1–7 of TESTING_AND_VERIFICATION_STRATEGY green in CI |
| Contract change | Schemas + fixtures + kit updated together; kit green |
| Security-relevant | Security test layer + secret scan + audit review |
| Central integration | Stage E suite per INTEGRATION_AND_RELEASE_STANDARD §5 |
| Release | Stage C/D evidence links, licence assessment current |

A skipped or unexecuted check is reported as such — never as passed.

## 5. Review requirements

- Independent review: the implementer does not approve their own integration-stage PR.
- Reviewers verify evidence claims by re-running or inspecting CI output, not by trusting the description.
- For multi-tool work, the task packet's acceptance criteria are the review checklist (see AI_TOOL_COORDINATION_WORKFLOW).
- Requested changes block merge; approvals are recorded on the PR.

## 6. Versioning and release

- Semantic versioning per `MODULE_VERSIONING_AND_RELEASE_POLICY.md`; `VERSION` file is canonical; tag `vX.Y.Z`.
- `CHANGELOG.md` entry per release (Keep a Changelog style): Added/Changed/Fixed/Security/Deprecated.
- Release only after: contract kit green, security gates passed, licence assessment current, Stage C/D evidence linked.
- Central platform pins module versions deliberately; upgrades are pin bumps with regression runs.

## 7. Release checklist

1. `VERSION` bumped; tag `vX.Y.Z` created.
2. `CHANGELOG.md` updated.
3. `docs/licence-assessment.md` current.
4. Contract fixtures versioned and kit green.
5. Stage C report + Stage D evidence linked in PR/release notes.
6. For central integration: registry pin updated, feature flag stays off until Stage E verified.
7. Rollback path documented (repin previous version / flag off).

## 8. Prohibitions

- No force-push to shared branches, no history rewrite without explicit approval.
- No merging with failing required checks.
- No committing secrets, `.env`, data, models, voices, logs or backups.
- No claiming verification that was not executed.
- No AI/attribution trailers in commit messages or PR text beyond normal tool signatures the platform adds itself.
