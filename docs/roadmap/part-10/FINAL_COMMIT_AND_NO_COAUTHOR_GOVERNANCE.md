# Final commit and no-coauthor governance

**Status:** Absolute policy. A5 enforcement is not implemented.

## 1. Absolute rule

No SKYLAR commit in any repository may contain:

- `Co-authored-by` trailers.
- Co-author metadata.
- "Generated with" attribution footers.
- AI-generated attribution tags.
- Any equivalent co-author attribution.

This applies to every repository, branch, tool, agent, human-assisted workflow and future module.

Truthful author and committer identity is required. No impersonation or misrepresentation is allowed.

## 2. Commit convention

Use:

`type(scope): short description`

Examples:

- `feat(memory): add memory retrieval`
- `fix(api): handle invalid requests`
- `test(voice): add provider tests`
- `docs(mlops): update module guide`
- `refactor(chat): simplify response handling`

One logical change per commit.

## 3. A5 status

A5 is not implemented or verified. These files are absent:

- `.github/workflows/no-coauthor.yml`
- `backend/scripts/sync_agent_rules.py`

Only `.github/workflows/ci.yml` exists. SIM-25 remains `BLOCKED`.

Do not claim automatic enforcement. A synthetic local detector demonstrates concept only. It is not GitHub CI or branch protection.

## 4. Required future A5 evidence

To prove A5, the future implementation must show:

- Workflow file present and syntax-valid.
- Rule-sync script present and tested.
- CI run on a commit with a forbidden trailer fails.
- CI run on a valid commit passes.
- Hosted-agent default attribution settings are disabled or restricted.
- Branch protection requires the check.
- Merge and squash strategies do not append forbidden trailers.
- Evidence records commit, workflow run, branch and timestamp.

## 5. Production commit controls before A5

Until A5 exists and is verified:

- Use manual commit process.
- Inspect final commit message and metadata.
- Verify no prohibited attribution.
- Verify truthful author and committer identity.
- Require applicable user approval.
- Record verification evidence.

Do not enter a multi-agent autonomous commit workflow while A5 remains unverified.

## 6. Part 10 documentation commit

The Part 10 documentation commit uses:

`docs(skylar): finalize master development plan`

It must be staged explicitly, verified before and after commit, and kept local only. It must not push, merge, release or deploy.
