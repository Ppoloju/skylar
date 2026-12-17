# Final repository and submodule governance

**Status:** Part 10 governance. No repository or submodule was created.

## 1. Naming and registry

The approved naming convention is `skylar-module-<module-name>`. The central repository is `skylar`.

The registry contains 29 entries: central `skylar`, E01–E11 and M01–M17. Part 9 verified name uniqueness and convention compliance. Descriptions are accurate for proposed scope and must not imply implemented functionality.

## 2. Independent repository model

Every approved module will eventually have:

1. Its own GitHub repository.
2. Its own implementation and tests.
3. Its own documentation.
4. Its own dependency and lockfile management.
5. Its own CI and quality checks.
6. Its own security and licence review.
7. Its own changelog and release history.
8. A corresponding same-named folder inside central `skylar`.

The module repository is the source of truth for module implementation. Central `skylar` is the source of truth for integration and orchestration.

## 3. Git submodule recommendation

Part 9 tested Git submodules using disposable local repositories. Result: `SUBMODULES_RECOMMENDED`.

Verified locally:

- Independent module commit history.
- Exact same-name folder convention: `modules/skylar-module-chat`.
- `.gitmodules` content.
- Pinned module commit behaviour and controlled updates.
- Plain clone without recursive submodules.
- Submodule initialization and update.
- Recursive clone.
- Older central commit pin restore.
- Missing repository failure and recovery.
- Inaccessible private repository failure.
- Safe removal and replacement.

Unverified:

- GitHub private repository authentication.
- GitHub Actions checkout permissions.
- Branch protection and repository permissions.
- Production CI behaviour.

Therefore, the recommendation is evidence-based for local mechanics only. It does not prove production GitHub behaviour.

## 4. Comparison

| Approach | Assessment |
|---|---|
| Git submodules | Recommended for controlled pinning and independent module history |
| Git subtree | Alternative; different update and attribution behaviour |
| Copied folders | Not recommended; uncontrolled duplication and history loss |
| Other approaches | No additional approach justified by current evidence |

## 5. Incremental repository creation

Do not create all 28 module repositories in advance. Create repositories only when a module is approved and ready for development.

Required sequence:

1. Confirm approved scope.
2. Verify ownership and boundaries.
3. Confirm dependencies.
4. Confirm repository name and description.
5. Obtain explicit repository-creation approval.
6. Create repository.
7. Establish permissions, branch protections and CI.
8. Establish documentation, tests and standards.
9. Assign one implementation owner.
10. Implement approved scope.
11. Verify tests, security and contract compatibility.
12. Produce evidence and completion report.
13. Obtain approval for central integration.
14. Register repository in central module registry.
15. Add Git submodule when approved.
16. Pin verified module commit.
17. Run central integration and regression tests.
18. Verify rollback and compatibility.
19. Review against master plan.
20. Record milestone and approval status.

## 6. `.gitmodules` governance

Future `.gitmodules` must be reviewed before commit. It must record module path, URL and branch. URLs must use approved repository identities. Branch changes and URL changes require explicit approval and evidence.

No submodule may be added to `Ppoloju/skylar` during Part 10.
