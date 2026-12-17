# Git commit and no-coauthor policy

**Status:** Part 8 mandatory policy and enforcement design. **No hook, workflow, script, tool setting or repository configuration was created.** The policy is not yet enforced automatically; A5 implementation is pending Q16.
**Date:** 2026-12-17
**Baseline:** `main` @ `72edc70`
**Scope:** Central `skylar` repository, every future module repository, every branch, commit, PR and development phase, and every authorised coding tool.
**Related:** [`AGENTS.md`](../../../AGENTS.md), [`PULL_REQUEST_AND_RELEASE_WORKFLOW.md`](../part-05/PULL_REQUEST_AND_RELEASE_WORKFLOW.md), [`EXISTING_SKYLAR_STABILISATION_ROADMAP.md`](../part-04/EXISTING_SKYLAR_STABILISATION_ROADMAP.md) (A5), [`CROSS_AGENT_HANDOFF_AND_RECOVERY_SPECIFICATION.md`](CROSS_AGENT_HANDOFF_AND_RECOVERY_SPECIFICATION.md)

---

## 1. Scope and existing rules

`AGENTS.md` already requires: no co-author lines, "Generated with" footers or any AI/attribution trailers; commit only when the user asks; short, specific messages that say why. This Part 8 policy defines one uniform convention and the enforcement design for every SKYLAR repository and every authorised tool.

It applies to:

- Freebuff, Devin, GitHub Copilot, GitHub Codespaces, Antigravity, Google Jules;
- any future authorised coding tool;
- the central `skylar` repository and every module repository (`E01–E11`, `M01–M17`);
- every branch, commit, pull request, merge and development phase.

**Part 8 did not implement any enforcement artefact.** Part 7 confirmed `.github/workflows/no-coauthor.yml` and `backend/scripts/sync_agent_rules.py` are missing (P7-B11/P8-F05); only `.github/workflows/ci.yml` exists.

---

## 2. Uniform commit message convention

### 2.1 Format

```text
type(scope): short description
```

Optional body (only when necessary): one or two short sentences on **why** the change is needed, not a file list. No trailers, footers, signatures, emoji or AI attribution.

### 2.2 Approved types

| Type | Use for |
|---|---|
| `feat` | New user-visible or module capability |
| `fix` | Correct a defect |
| `test` | Add or change tests only |
| `docs` | Documentation only |
| `refactor` | Code change without new behaviour |
| `chore` | Maintenance, tooling, configuration, housekeeping |
| `perf` | Performance improvement |
| `ci` | CI workflow and pipeline changes |

Do not invent new types without updating this policy. One logical change per commit.

### 2.3 Scope rules

- Lowercase short module/domain token without spaces: `api`, `chat`, `memory`, `voice`, `mlops`, `agents`, `contracts`, `ci`, `docs`, `security`, `tools`, `data`, `eval`, `research`, `presence`, `ui`, `deps`, `repo`, or a module/area name from the registry.
- For a module repository, the scope is normally the module short name or subsystem (for example `voice`, `llm`, `security`).
- Scope must reflect the touched area; it must not be an AI-tool name.

### 2.4 Character and wording guidance

- Full subject line (`type(scope): description`): **≤72 characters**; hard limit 100.
- Description: imperative, lowercase start, specific, no trailing period, no vague words ("update stuff", "fixes", "changes", "WIP" unless the packet explicitly authorises a clearly marked checkpoint commit on an unshared branch — and even then keep it specific).
- Optional body: at most two short sentences saying why; no bullet file lists; no trailers. Total message should stay short.
- Commit only when the user asks or a task packet explicitly authorises commits. Finishing work is not permission to commit.
- Messages are plain text; no `Co-authored-by`, no AI/attribution headers, no "Generated with" lines.

### 2.5 Examples

| Valid | Why valid |
|---|---|
| `feat(memory): add memory retrieval` | Correct type/scope, short, imperative |
| `fix(api): handle invalid requests` | Clear defect and area |
| `test(voice): add provider tests` | Test-only change |
| `docs(mlops): update module guide` | Docs-only change |
| `refactor(chat): simplify response handling` | Refactor only |
| `chore(ci): update validation workflow` | CI/maintenance |
| `fix(contracts): reject unknown fields` | Specific and scoped |

| Invalid | Why invalid |
|---|---|
| `Update stuff` | Missing type/scope; vague |
| `feat: Added new feature for the memory module.` | Missing scope; past tense; trailing period; vague |
| `fix(memory): fix the bug where the agent sometimes fails to retrieve the correct memory item from the database` | Too long; vague; no measurement |
| `feat(AI): changes` | Tool name as scope; vague |
| `feat(memory): add retrieval` + `Co-authored-by: ...` | Prohibited trailer |
| `feat(memory): add retrieval` + `Generated with ...` | Prohibited attribution footer |

---

## 3. Absolute no-coauthor policy

**This is an absolute, non-negotiable policy. There are no exceptions by tool, repository, branch, commit, phase or convenience.**

Forbidden in **every** commit message in every SKYLAR repository:

- any `Co-authored-by:` / `Co-Authored-By:` / `Co-authored by` line or trailer (human or AI);
- any co-author attribution tag or metadata;
- any AI/attribution footer or trailer, including `Generated with`, `Generated-by`, `Built with`, `Assisted-by`, `Made-with`, `AI-Assisted-By`, `Signed-off-by` AI attribution, `Agent-Logs-Url` attribution trailers if they violate policy, or similar;
- any trailer block or footer of any kind (messages end at the message itself);
- tool names or AI model names in the message claiming authorship/co-authorship.

Also prohibited:

- allowing an agent or platform to add such trailers automatically;
- exempting a tool because it adds them by default;
- "keeping" a trailer because the author is the human (human co-author trailers are also forbidden);
- merging a PR whose commits contain a forbidden trailer (a violation blocks acceptance until corrected).

**Corporate/account attribution note:** Platform-added commit signatures (for example GitHub's cryptographic signature verified display) are not commit-message trailers and are allowed. The commit author/committer identity is handled separately in §4 and must be truthful.

### 3.1 Tool defaults that conflict with the policy (verified 2026-12-17)

| Tool/path | Documented default | Required SKYLAR disposition |
|---|---|---|
| **GitHub Copilot cloud/coding agent** | Official GitHub docs: every commit is authored by Copilot and the human who assigned the task is marked as co-author; commit includes session-log link/trailer (documentation_only). | **Do not use the Copilot cloud agent path for SKYLAR commits while it adds co-author metadata.** Use Copilot for in-editor assistance, tests and review; a compliant owner/human creates commits. Any Copilot PR branch containing forbidden trailers is blocked by CI and must not be merged. |
| **GitHub Copilot CLI** | Adds `Co-authored-by: Copilot <...>` by default; `includeCoAuthoredBy: false` in settings can disable it for the main session, but an open issue reports subagent commits still add it; VS Code agent-host has a separate default-on setting (`chat.agentHost.copilot.includeCoAuthoredBy`, reportedly default true) (documentation_only/reported). | Configure and verify all relevant settings to off/disabled before any authorised commit; do not use subagent commit paths unless verified; CI blocks any violation. If compliance cannot be verified, the user/another compliant tool commits. |
| **Devin** | CLI config `attribution: true` by default adds "Generated with Devin" and `Co-Authored-By: Devin` to commits and PRs; setting `attribution: false` omits both (documentation_only). | Set `attribution: false` (or equivalent platform setting) and verify with a synthetic test repo before assigning commit-authorised work; otherwise Devin produces diffs/branches without commits or is not assigned. |
| **Google Jules** | Historical: Jules appears as commit author; PRs can be created by Jules. Product is read-only/closing (documentation_only). | Unavailable; no new commits. If ever restored, re-verify attribution and require compliance before use. |
| **Freebuff** | No documented co-author trailer; commit message written by agent; commit/push only when asked (documentation_only). | Add explicit instruction in agent rules; CI check remains authoritative; verify on first synthetic commit. |
| **Antigravity** | Commit/push user-initiated; agent may write commit message; no documented AI trailer (documentation_only). | Add explicit instruction; CI check authoritative; verify on first synthetic commit. |
| **GitHub Codespaces** | Human operator runs Git; no agent (documentation_only). | Standard user Git identity rules; CI/hook checks. |
| **GitHub hosted squash merge** | Reported that GitHub can append `Co-authored-by` trailers for every commit author on squash merge | Do not rely on squash merge to rewrite commits; require single-author PR branches or disable/avoid squash merge until verified; CI/periodic audit checks merged commit messages. |

---

## 4. Truthful authorship and Git identity policy

Removing co-author trailers must not create false authorship.

### 4.1 Rules

1. **No impersonation.** Never use another person's name/email, a fake GitHub noreply address, a borrowed identity, or `--author` to spoof someone. Never claim a human authored or reviewed work they did not.
2. **Approved identities only.** Each repository has an identity allow-list (Git author/committer names and emails). Commits with unknown identities fail the metadata check.
3. **Four declared identity modes** (recorded in the task packet `identity_mode` and handoff):
   - `human` — the user/account owner commits through their own Git identity (name + GitHub account email/noreply). Used for user-written commits and GitHub UI merges/squashes attributed to the user.
   - `platform_agent` — a hosted agent commits under its own platform identity (for example a GitHub Copilot app bot when used; Copilot cloud commit paths are restricted by §3.1). Keep the platform's real author/committer; never rewrite it to the user; never add a co-author trailer.
   - `local_agent_authorised_user_identity` — a local tool commits using the repository's approved human identity **only when the task packet explicitly authorises the commit and records the user as the authorising account owner on whose behalf the commit is made**. The task packet/handoff names the tool as implementing agent; no co-author trailer is added. This is the user's own identity and approval boundary, not impersonation.
   - `local_agent_declared_identity` — a neutral, declared tool identity approved in the task packet (for example `SKYLAR Agent (Freebuff) <skylar-agent+freebuff@users.noreply.github.com>`), configured **only** for that repo/worktree. It must not mimic the user's name/email. Use this when the user does not want their identity on agent-created commits.
4. **No global changes.** Agents must not change global Git config (`git config --global`). Identity for a local-agent commit is set per-repository or per-worktree by the user/coordinator before the session.
5. **Author and committer** must both come from the approved allow-list and match the declared mode. Platform-maintained committer differences (for example GitHub merge attribution) are recorded in the task/handoff evidence.
6. **Do not misrepresent tool involvement.** The implementing tool and session are recorded in the task packet, handoff and evidence. No tool is added as a co-author; no human is listed as co-author.
7. **Approval boundary.** Only the user/authorised reviewer approves and merges. A human "who assigned the task" is not automatically a co-author; no co-author trailer should be generated for them either.

### 4.2 Example identity decisions

| Scenario | Mode | Author/committer | Notes |
|---|---|---|---|
| User writes a commit in their editor | `human` | User's approved GitHub identity | Normal case |
| User merges a PR in GitHub UI | `human` (platform merge) | GitHub account/approved merge attribution | Verify merged commit message has no trailers |
| Freebuff commits after explicit task-packet authorisation using user's approved repo identity | `local_agent_authorised_user_identity` | User identity, recorded as tool-created on user's behalf | No co-author trailer; tool named in packet/evidence |
| Antigravity commits in an isolated worktree under a neutral tool identity | `local_agent_declared_identity` | Declared `SKYLAR Agent (Antigravity)` identity | Per-worktree config only; no spoofing |
| Hosted agent with platform bot identity | `platform_agent` | Platform's actual identity | Only if commit path complies with §3; otherwise blocked |

---

## 5. Enforcement design across all repositories

Enforcement is layered; **CI is authoritative**. Every repository template must include the same policy, checks and instructions.

### 5.1 Layer 1 — shared agent instructions and contribution rules

- `AGENTS.md` already contains the no-coauthor rule. Module repository templates must include `AGENTS.md` (or link/copy the approved rules) and `CONTRIBUTING.md` stating the commit convention and absolute no-coauthor policy.
- Tool instruction files must say: never add co-author/AI trailers; use `type(scope): short description`; commit only when asked/authorised; never push/merge/deploy.
- A future `sync_agent_rules.py` (A5; not created in Part 8) design: single approved source rules block → synchronised into repository/tool rule locations (for example `AGENTS.md`, `.github/copilot-instructions.md`, tool-specific rule files already accepted by the fixed tools such as AGENTS.md/GEMINI.md/copilot instructions) with a dry-run/diff check in CI that fails if a copy drifts. It must not edit `idea/`, ledger or decisions. Acceptance: running the sync in check mode produces zero diff across all repos.

### 5.2 Layer 2 — local commit hooks (convenience, not authoritative)

- A repository `commit-msg` hook validates the message format and rejects forbidden trailers/patterns. Installed per clone/user via an approved hook path; Codespaces/cloud sessions may require devcontainer setup.
- Hooks are bypassable (`--no-verify`); bypass requires explicit user authorisation and is recorded in the task/evidence. Hooks never replace CI.
- The hook must not contain secrets, must not call the network, and must work on Windows Git Bash and Linux.
- Not implemented in Part 8.

### 5.3 Layer 3 — CI workflow `no-coauthor.yml` (authoritative)

Designed behaviour (not created in Part 8):

- **Triggers:** pull requests to protected branches; pushes to any branch; optionally scheduled/periodic compliance scan. Works on central and every module repository.
- **Commit range:** PR: base merge-base..head; push: before..after (new branch: full range up to configured depth or repository scan); default-branch scan for periodic audit.
- **Checks:**
  1. forbidden trailer/pattern scan over full commit messages (case-insensitive) — `Co-authored-by`, `Co-authored by`, AI/attribution footers/trailers (`Generated with`, `Generated-by`, `Assisted-by`, `Made-with`, `AI-Assisted`, `Agent-Logs-Url` attribution), trailer blocks/footers;
  2. commit subject format `^(feat|fix|test|docs|refactor|chore|perf|ci)\([a-z0-9][a-z0-9-]*\): [a-z0-9].{1,68}$` (subject ≤72 chars, no trailing period; allow documented exceptions only for merge/revert commits generated by GitHub, which are still checked for trailers);
  3. author/committer identity against the repository-approved allow-list and task-declared identity mode where available;
  4. optional PR-body/PR-text AI attribution/footer scan;
  5. report the offending SHA, file/message excerpt (redacted), rule ID and remediation steps.
- **Failure behaviour:** job exits non-zero; required check blocks PR merge; output is machine-readable and linked in the PR; no auto-fix, no auto-rewrite, no auto-merge. The workflow never prints secrets.
- **Platform:** SHA-pinned actions or repository-local Python/shell validation; runs within GitHub Actions free tier; no paid dependency; offline (no external network) for the scan.
- **Scope:** applies identically to all repositories through the module repository template and branch protection required checks.

### 5.4 Layer 4 — pull-request and branch-protection checks

- PR template requires: summary, scope, contract impact, test evidence, security/licence impact, rollback, and the checklist including "No AI attribution/co-author trailers".
- Branch protection/rulesets on `main`: require PR, require the no-coauthor check (and other required checks), require independent review, block direct pushes/force-push/deletion, restrict bypass; disable auto-merge/Agent Merge/auto-approver for agents; configure merge strategy that does not create co-author trailers.
- Reviewer inspects commit metadata as part of independent review; approval does not override a failing check.
- No admin bypass without explicit user approval recorded; repeated bypass is an audit finding.

### 5.5 Layer 5 — periodic compliance checks (manual until authorised automation)

- Monthly (or before each release/authorisation) scan default branches of central and active module repositories for forbidden trailers, invalid commit subjects and unauthorised identity modes.
- Record results in the coordination evidence area; report findings to the user; do not rewrite history silently.

### 5.6 Violation handling

| Violation | Immediate effect | Correction | Escalation/approval |
|---|---|---|---|
| Forbidden trailer in a commit on an unshared task branch | Commit/PR is blocked; do not merge | On the unshared branch only, the owner/user removes the trailer by amending/rewriting the local commit(s) with explicit user approval; re-run checks; record incident | User/coordinator; never auto-rewrite by agent |
| Violation on a shared branch / merged commit | Block further merges; open incident; do not force-push | User decides forward-fix (revert/new commit) vs authorised history correction; record; re-scan | User; maintainers; history rewrite requires explicit approval |
| AI attribution appended by tool default | Job fails; treat as policy violation; adjust tool setting or restrict path | Disable setting/remove tool from commit path; re-verify on synthetic repo before reuse | Coordinator/user |
| Wrong/false identity | Block; treat as security/governance issue | Correct per policy with user approval; record; never repeat | User; security reviewer |
| Commit format violation (wrong type/length) | Block PR check | Author/owner corrects message on unshared branch; record | Coordinator/reviewer |

**No exception is made for any tool, including if the platform adds the trailer automatically.**

---

## 6. Implementation plan and acceptance criteria (A5; not implemented in Part 8)

When the user authorises A5 (Q16 open), the implementation will be a later stage task with its own task packet and review. Planned artefacts:

1. `.github/workflows/no-coauthor.yml` in central `skylar` and the module repository template.
2. A repository-local commit-message validator (script/module + tests) used by the workflow and optionally hooks.
3. `backend/scripts/sync_agent_rules.py` (or approved equivalent) that synchronises the shared rules block and checks drift.
4. Optional `commit-msg` hook contract/setup instructions for local repos/Codespaces.
5. Policy text in `AGENTS.md`/`CONTRIBUTING.md`/`.github/pull_request_template.md` and module template.
6. Branch-protection/ruleset configuration checklist for each repo.

Acceptance criteria for A5 (Part 9 simulations SIM-21–SIM-26 test the design):

- [ ] A commit with `Co-authored-by:` (any case/variant), `Generated with`, or any AI attribution footer fails the required check and blocks PR acceptance.
- [ ] A valid `type(scope): short description` commit passes.
- [ ] A malformed subject (bad type, missing scope, >72 chars, trailing period) fails the check.
- [ ] A synthetic PR with a forbidden trailer is blocked; after authorised correction on the unshared branch, the same PR passes.
- [ ] A tool-default case (simulated Copilot/Devin setting) is caught even if instructions are ignored.
- [ ] The rule-sync check fails on drift and passes when rule files match the approved block.
- [ ] Identity allow-list check catches unknown/spoofed author/committer.
- [ ] Workflow runs offline on GitHub Actions free tier, uses SHA-pinned actions, leaks no secrets, and works in central + module template.
- [ ] All existing central checks remain green (`tasks.py check` and CI after A1); documentation updated; no `[X]` ticked without evidence.
- [ ] Tested on a synthetic repo first; no production repository created by the test.

**Part 8 did not create any of these files.** Part 9 simulates the policy; actual implementation requires explicit user authorisation after Part 10.
