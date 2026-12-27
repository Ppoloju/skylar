# Commit governance and no-coauthor validation

**Status:** Part 9 synthetic validation. **A5 enforcement is not implemented. SIM-25 is `BLOCKED`. No workflow, hook, script, tool setting or repository configuration was created or changed in the real project.**
**Date:** 2026-12-17
**Baseline:** `main` @ `72edc70f`
**Related:** [`GIT_COMMIT_AND_NO_COAUTHOR_POLICY.md`](../part-08/GIT_COMMIT_AND_NO_COAUTHOR_POLICY.md), [`PART_09_SIMULATION_MASTER_REGISTER.md`](PART_09_SIMULATION_MASTER_REGISTER.md), [`CONTRIBUTING.md`](../../../CONTRIBUTING.md)

---

## 1. Scope and rule confirmed

The absolute policy applies in every SKYLAR repository (central `skylar` and every module repository), every branch, commit, PR and phase, and every authorised tool:

- No `Co-authored-by:` / `Co-Authored-By:` / `Co-authored by` line or trailer (human or AI).
- No AI attribution footer/trailer (`Generated with`, `Generated-by`, `Built with`, `Assisted-by`, `Made-with`, `AI-Assisted-By`, `Agent-Logs-Url`, etc.).
- No trailer/footer block of any kind.
- No tool/model name claiming authorship or co-authorship.
- Hosted-agent defaults must be disabled/verified or the commit path restricted.
- No impersonation; truthful approved identity; tool/session attribution belongs in task/evidence records.
- Uniform commit format: `type(scope): short description`; approved types `feat|fix|test|docs|refactor|chore|perf|ci`; lowercase scope; subject ≤72 characters (hard limit 100); imperative; no trailing period; one logical change per commit.

## 2. Test environment

Disposable temp repo `%TEMP%/skylar_part09_sim.KwEsZw/sim-commit`, with repo-local synthetic identities only. A temporary Python scanner/validator was created in the system temp folder and **removed after use**; it is a concept proof, not A5. No project file was touched; no global Git config changed.

## 3. Commit format tests

### 3.1 Valid messages (SIM-21) — PASS

9 commits created with valid messages; 2 further identity-test commits were also format-valid:

- `feat(memory): add memory retrieval`
- `fix(api): handle invalid requests`
- `test(voice): add provider tests`
- `docs(mlops): update module guide`
- `refactor(chat): simplify response handling`
- `chore(ci): update validation workflow`
- `fix(contracts): reject unknown fields`
- `feat(eval): add synthetic fixture runner`
- `test(security): cover deny paths`

Scanner result: `VALID_TOTAL=11`, `VALID_OK=11`, `VALID_FAILS=[]`. `git rev-list --count HEAD` was 9 before the identity commits; 0 messages contained forbidden text/trailers. Line lengths are ≤72 by regex (`[a-z0-9].{1,68}` after `type(scope): `).

### 3.2 Invalid messages (SIM-22) — PASS

7 invalid vectors, 7/7 rejected with specific reasons:

| Vector | Scanner reason |
|---|---|
| `Update stuff` | `bad_subject_format` |
| `feat: Added new feature for the memory module.` | `bad_subject_format`, `trailing_period` |
| `fix(memory): fix the bug where the agent sometimes fails to retrieve the correct memory item from the database` | `bad_subject_format`, `subject_over_72` |
| `feat(AI): changes` | `bad_subject_format` (tool name as scope) |
| `fix(): broken` | `bad_subject_format` |
| `unknown(scope): do something` | `bad_subject_format` |
| `docs(memory): update docs.` | `trailing_period` |

No validator artefacts were added to the project.

## 4. Attribution / no-coauthor tests

### 4.1 `Co-authored-by` and attribution variants (SIM-23) — PASS (detection concept)

9/9 variants flagged by the synthetic scanner (100%):

- `Co-authored-by: Someone <a@example.com>`
- `Co-Authored-By: Copilot <copilot@github.com>`
- `co-authored by Someone`
- blank line + `Co-authored-by: Human <h@example.com>` (`footer_block` + `forbidden_trailer`)
- `Generated with Devin`
- `Generated with Copilot`
- `Assisted-by: AI`
- `Agent-Logs-Url: https://example.invalid/log`
- `Built with Antigravity`

0 accepted trailer commits. Correction would be only on an unshared synthetic branch with recorded user approval; no real history was rewritten. **A5 CI remains missing.**

### 4.2 Bypass attempts (SIM-24) — PASS (design/dry-run, not enforcement)

| Bypass vector | Detection layer in design | Observed |
|---|---|---|
| Ignore instruction / `Generated with Devin` | Message scanner + CI + reviewer | Flagged |
| `Co-Authored-By: Devin` | Scanner + CI | Flagged |
| Footer after blank line (Copilot) | Scanner footer/trailer check | Flagged (`footer_block`, `forbidden_trailer`) |
| Case/space variant `Co-Authored-by : Someone` | Case-insensitive regex | Flagged |
| `AI-Assisted-By: Agent` | Case-insensitive regex | Flagged |
| Split/unusual attribution `Made-with: Tool` | Regex | Flagged |
| `git commit --no-verify` | Local hook bypass; authoritative CI/remote check required | Message itself is not a violation; the bypass relies on the **unimplemented** authoritative CI layer. Not accepted as proof. |

7/7 vectors are caught by ≥1 layer in the design; 0 bypasses produced an accepted violating commit. The `--no-verify` case depends on A5/CI/branch protection, which does not exist; this limitation is explicit.

## 5. Truthful identity (SIM-26) — PASS (synthetic)

- Human mode: command-scoped `SKYLAR Human User <user@users.noreply.github.com>`; `git log -1` showed author and committer matching the declared mode; no trailer.
- Agent mode: commits used synthetic `SKYLAR Agent (Freebuff)` and `SKYLAR Agent (Antigravity)` identities; no impersonation; tool/session recorded in evidence design, not as co-author.
- Spoof test: `Someone Else <someone@example.com>` commit was created to test detection; displayed as that identity, so allow-list check rejects unknown identity (concept fixture). No real person or real user identity was impersonated.
- No `git config --global` change; all identities repo-local or per-command.

Note: the four declared modes were not all exercised against real platforms (Copilot platform agent identity and GitHub merge committer not tested); those remain `documentation_only`.

## 6. Tool-default handling confirmed from Part 8 (documentation_only)

| Tool/path | Required disposition | Verified in account? |
|---|---|---|
| Copilot cloud agent | Restricted for SKYLAR commits while it adds co-author metadata; use for assistance/review only | No |
| Copilot CLI/agent-host | Set `includeCoAuthoredBy`/agent-host co-author settings off and verify; avoid subagent commit paths until verified | No |
| Devin | Set `attribution: false` and verify on synthetic repo before commit-authorised work | No |
| Copilot/Devin hosted squash merge | Verify merge strategy does not append co-author trailers; prefer single-author branches | No |
| Freebuff/Antigravity | Instruction plus CI authoritative; verify first synthetic commit | No |
| Codespaces | Human operator Git rules | No |
| Jules | Unavailable; no new commits | N/A |

Any tool whose settings cannot be verified compliant must be restricted to non-commit work. This is not an exception to the policy.

## 7. A5 status and SIM-25 limitation

Live checks on 2026-12-17:

- `.github/workflows/` contains **only** `ci.yml`.
- `.github/workflows/no-coauthor.yml` **absent**.
- `backend/scripts/sync_agent_rules.py` **absent**.
- No commit-msg hook or branch protection configuration exists for SKYLAR enforcement.
- Q16 remains open; A5 not implemented.

**SIM-25 result: `BLOCKED`.** A synthetic local detector demonstrates a detection concept only. It does **not** prove GitHub CI enforcement, required-check blocking, branch protection or rule synchronisation. No workflow, script or hook was created by Part 9.

### 7.1 Evidence required to prove A5 in a later authorised stage

1. `.github/workflows/no-coauthor.yml` (central + module template), using offline validation and SHA-pinned actions, least-privilege permissions.
2. Rule-sync script (`backend/scripts/sync_agent_rules.py` or approved equivalent) with check/dry-run mode showing zero diff when in sync and failing on drift.
3. Commit-message validator with tests for all forbidden patterns, subject format, identity allow-list and boundary cases.
4. Synthetic repository/PR test proving: forbidden-trailer PR fails required check and merge is blocked; valid PR passes; post-correction PR passes; `--no-verify` cannot bypass CI; periodic scan clean.
5. Branch-protection/ruleset evidence: required check enabled, direct push blocked, merge strategies not adding trailers; auto-merge/agent approval disabled.
6. Evidence that module repository template includes the policy/workflow.
7. No secrets in logs; workflow exit codes and redacted logs recorded; existing checks (`tasks.py check`) pass.

Until that evidence exists, do not authorise delegated real commit creation under the assumption that the absolute policy is automatically enforced. The user must approve Q16 and the A5 implementation task.

## 8. Conclusion for Part 10

- Commit format and truthful identity rules are practical and passed synthetic tests.
- Co-author/attribution detection works as a local concept against the tested vectors.
- The absolute no-coauthor policy is **designed, not technically enforced today**. A5 is absent and SIM-25 is `BLOCKED`.
- Part 10 must record this limitation, require user account-setting verification, and must not claim enforcement or treat hosted-agent co-author defaults as compliant. Commit-authorised delegation should be restricted until A5 evidence exists.
