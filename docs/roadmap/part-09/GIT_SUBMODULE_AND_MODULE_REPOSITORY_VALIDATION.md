# Git submodule and module repository validation

**Status:** Part 9 validation on disposable local repositories only. **No submodule was added to `Ppoloju/skylar`; no GitHub repository was created or reserved.**
**Date:** 2026-12-17
**Baseline:** `main` @ `72edc70f`
**Related:** [`REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md`](../part-08/REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md), [`ORCHESTRATION_ARCHITECTURE.md`](../part-08/ORCHESTRATION_ARCHITECTURE.md), [`PART_09_SIMULATION_MASTER_REGISTER.md`](PART_09_SIMULATION_MASTER_REGISTER.md)

---

## 1. Requirement validated

Every approved module must eventually have:

1. Its own independent GitHub repository.
2. A corresponding folder inside central `skylar`.
3. A folder name exactly equal to the module repository name (`modules/skylar-module-<name>`).
4. Independent source history, development, testing and release management.
5. Controlled integration with central SKYLAR.

The module repository is the source of truth for module implementation. Central `skylar` is the source of truth for integration and orchestration. The central folder must not become an uncontrolled duplicate source copy.

## 2. Local simulation environment

Disposable temp root `%TEMP%/skylar_part09_sim.KwEsZw/sub`, outside the SKYLAR working tree. Synthetic repositories:

- Module repo `skylar-module-chat` (initial commit `f3c0685690409b6b8a0f1ad61448b1a650b7acb2`; feature commit `137b78ecee9e586b3906e8f389d7c4ff3fa93631`).
- Central repo `skylar` (base commit `94d64f07710735992966086ddf64b5fe5dd421b0`; submodule add commit `09a5fb1`; pin-update commit `8f827d8`).
- File-path URLs only; no GitHub, no network, no real credentials.

## 3. Submodule test results

| # | Test | Command / method | Observed result |
|---:|---|---|---|
| 1 | Independent module history | `git init`, two commits in `skylar-module-chat` | Independent history `f3c0685` → `137b78e`; 2 commits |
| 2 | Add as submodule | `git -c protocol.file.allow=always submodule add <temp>/skylar-module-chat modules/skylar-module-chat` | Added at exact same-name path; commit `09a5fb1` |
| 3 | Same-name folder convention | `path = modules/skylar-module-chat` | `.gitmodules` uses exact repo name; `git submodule status` shows `modules/skylar-module-chat` |
| 4 | `.gitmodules` content | `cat .gitmodules` | `[submodule "modules/skylar-module-chat"]`, `path`, `url` (temp file URL for simulation) |
| 5 | Pinned module commit | `git submodule status`; `git ls-tree HEAD modules/skylar-module-chat` | Gitlink pin `f3c0685…`; status shows ` f3c0685… modules/skylar-module-chat` |
| 6 | Update pinned commit | fetch + checkout `137b78e` inside submodule; `git add` + commit | Central pin updated to `137b78e…` in commit `8f827d8` |
| 7 | Clone without recursive | `git clone -q skylar skylar-plain` | Submodule directory empty; `git submodule status` showed `-137b78e…` (uninitialised) |
| 8 | Init/update submodules | `git submodule update --init` | Exit 0; files `README.md`, `feature.txt` present; pin `137b78e…` |
| 9 | Clone recursive | `git clone -q --recursive skylar skylar-recursive` | Exit 0; submodule initialised at `137b78e…`; files present |
| 10 | Checkout older central commit | `git checkout 09a5fb1`; `git ls-tree`; `submodule update --init` | Central gitlink pin `f3c0685…`; `SUBMODULE_AFTER_UPDATE=f3c0685` (older module version restored) |
| 11 | Missing/unavailable module repo | Rename module repo; `git clone --recursive` | Clone failed with access/not-exists error, `MISSING_CLONE_EXIT=1`; central clone could exist without submodule content; `git submodule status` showed uninitialised `-137b78e…` |
| 12 | Inaccessible private repo (simulated) | Submodule add `https://invalid.example.invalid/private/module.git` | Failed DNS/access resolution; `PRIVATE_ADD_EXIT=128`; no credentials requested/used; no partial repo committed |
| 13 | Recovery after module unavailable | Restore module repo path; `submodule update --init` in partial clone | `RECOVERY_EXIT=0`; files restored (`README.md`, `feature.txt`); central working tree usable |
| 14 | Remove/replace submodule safely | `git submodule deinit -f`, `git rm`, remove `.git/modules/...`, commit | `AFTER_REMOVE_STATUS` empty; `GITMODULES_ENTRIES=0`; commit `e5b2ffb`; temp repo only |

### 3.1 Notes and limitations

- The local file-path URL is a simulation substitute for a GitHub URL. GitHub private repository authentication, fine-grained tokens, SSH keys and Actions `GITHUB_TOKEN` checkout permissions were **not** tested.
- A central clone without `--recursive` does not contain module files until `submodule update --init`; this is expected but must be communicated in onboarding instructions.
- A missing module repo blocks initialisation of that submodule; central work in unrelated files is possible, but CI/integration jobs that need the module fail until access is restored. Recovery must never replace the submodule with a copied folder from an unrelated source.
- `git submodule update --remote` was not used; pin updates should be deliberate commits after module review, not automatic.
- `git checkout` of an older central commit changes the recorded gitlink; the working tree submodule stays at its previous checkout until `git submodule update --init` runs. Workflows must run that update when switching central commits.
- Removal requires cleaning both the index and `.git/modules`; standard documented sequence verified in the disposable environment.
- On Windows, Git warned about line-ending normalisation for text files; no content loss occurred. `.gitattributes` should be considered at repository template creation.

## 4. Comparison of integration approaches

| Criterion | Git submodules | Git subtree | Copied/duplicated folder |
|---|---|---|---|
| Independent repository history | Yes — module repo keeps full history; central stores gitlink + `.gitmodules` | Yes — module history is imported/merged into central; module repo remains separate if used as source | No — copy loses or detaches independent history unless a nested Git directory is committed (not supported cleanly) |
| Central integration | Explicit gitlink per module; clear boundary | Tree committed into central; simpler clone for non-expert users | Copy becomes a second source; drift and ownership confusion |
| Pinned commit behaviour | Exact commit SHA pinned in central tree; reproducible | No native pin; `subtree pull` brings latest (or selected commit) and creates new central commit; version tracking is manual | No pin semantics; central content is whatever was copied |
| Version updates | Deliberate `git add`/commit after module review; clear diff of gitlink | `subtree pull`/merge; commit history interleaved; version pin must be recorded separately | Manual recopy; easy to miss changes; no audit trail |
| Clone/checkout | Plain clone needs `--recursive` or `submodule update --init`; extra onboarding step | One clone contains all code; simplest onboarding | One clone contains code, but stale/duplicated |
| Offline/missing repo | Submodule path unavailable until initialised; recover when access returns | Central clone complete even when module remote is offline | Central copy always present (but may be stale/unauthorised) |
| Private auth/CI | Requires checkout tokens/SSH/submodule permissions; Actions needs `submodules: recursive` and token access | Central clone/CI needs no module remote access after import | No remote access for module code, but no controlled source update |
| Reproducibility | Strong: exact SHA pinned centrally | Good if commits pinned in release notes; tree state is exact | Poor: copy can diverge; no SHA provenance |
| Rollback | Revert central commit to previous gitlink; run `submodule update --init` | Revert central commit (includes code history) | Manual restore; no reliable history |
| Removal/replacement | Documented deinit/rm/cleanup; test passed | `subtree split`/history handling can be complex; removed tree still in history | Delete folder; loses provenance |
| Onboarding complexity | Medium — requires submodule knowledge/commands; document in README/devcontainer/Codespaces | Low — single clone | Low, but dangerous ownership model |
| Codespaces/local compatibility | Works with Git; devcontainer should run `git submodule update --init --recursive`; private auth must be configured | Works with plain clone | Works trivially, but wrong source model |
| Security/supply chain | Central can review and pin module commit; module permissions/visibility can be scoped; `.gitmodules` must be protected from silent URL changes | Code from module repo enters central history; access gone after import, but provenance must be recorded | Uncontrolled copies blur trust boundary; possible stale vulnerable code |
| Maintenance overhead | Medium: submodule updates, auth, CI recursive checkout, docs | Medium-low local, but history/update complexity; no clear pin | High long-term: drift, review duplication |

## 5. Recommendation

**`SUBMODULES_RECOMMENDED`**

Reasons (evidence-based, from the local simulation and comparison):

1. The requirement explicitly asks for independent module repositories and a central folder that points to the independent repository rather than a duplicate source copy. Submodules satisfy this directly: the central gitlink pins an exact module commit, while the module repository remains canonical.
2. Pinning behaviour was verified: central commit `09a5fb1` pinned `f3c0685`, update `8f827d8` pinned `137b78e`, and checking out the older central commit restored `f3c0685` after `submodule update --init`.
3. Clone, recursive clone, initialise, update, missing-repo failure and recovery, and safe removal all behaved predictably in disposable repositories.
4. Subtree keeps a convenient single clone but has no native pin; version control of module versions would rely on manual records and mixed history. Copied folders destroy source-of-truth ownership and are not acceptable for the stated architecture.

**Limitations and conditions:** local Git success is not proof of GitHub private auth, Actions checkout permissions, branch protection or Codespaces auth. Before production use, repository creation must configure read access for the central repo's CI/agents, `submodules: recursive` checkout where needed, protected `.gitmodules`, pinned module commits, and documented update/rollback procedures. `P9-F07`.

## 6. Future controlled workflow (recommended, not executed)

1. **Approval:** module approval and wave selection by user; D1/D2/D3/D4/D10 and module-specific gates resolved.
2. **Registry validation:** canonical module ID, repository name `skylar-module-<name>`, description, scope, exclusions and dependencies match the registry.
3. **Name/description confirmation:** user confirms name/description; check GitHub availability; no silent rename.
4. **Explicit user authorisation:** recorded for repository name, description, visibility (Q3), licence (Q2) and scope limits.
5. **Repository creation:** user creates the private repository (never an agent); least-privilege access; branch protection on `main`.
6. **Initial module commit:** template README identity block, licence assessment, docs, `.env.example`, `.gitignore`, `contracts/`, `tests/`, CI, standalone demo; valid `type(scope): short description`; no AI trailers.
7. **Central submodule registration:** user/coordinator adds `modules/<module-repo-name>` as a submodule pinned to the reviewed initial commit; root `.gitmodules` uses the exact module repository name and approved URL; commit reviewed by user.
8. **`.gitmodules` validation:** CI/check rejects unexpected path/name changes, non-HTTPS or unapproved URLs, and missing pins.
9. **Pinned commit verification:** `git ls-tree` pin matches reviewed module commit; `git submodule update --init` reproduces.
10. **CI checkout and integration testing:** workflows use `submodules: recursive` (or explicit init) with least-privilege token; contract/security/isolation tests run against pinned module.
11. **Version update process:** module repo changes are reviewed/merged under its own protection; central pin update is a separate reviewed commit; tests run after pin update.
12. **Rollback and removal:** revert pin commit or restore previous gitlink; for removal use `submodule deinit`, `git rm`, clean `.git/modules`, update `.gitmodules`, commit with user approval; never silently rewrite history or replace with copied folder.
13. **Evidence and registry update:** record creation authorisation, repo URL, pin SHA, CI results, visibility/licence and status in the governance registry; runtime `config/modules.yaml` only after approved integration.

The workflow remains incremental: only approved modules get repositories. Do not create all 28 in advance.

## 7. Conclusion for Part 10

Part 10 should adopt `SUBMODULES_RECOMMENDED` as the integration strategy, record the limitations above, and require GitHub-auth/CI/branch-protection evidence at repository creation time. It must not treat the local submodule simulation as proof of GitHub private authentication or production CI behaviour.
