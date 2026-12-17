# Module versioning and release policy

Status: **proposed**.

## 1. Two versions per module

Each module has:

1. **Module version**: semantic version of the module's own behaviour and API, for example `1.2.0`.
2. **Contract version**: version of the common SKYLAR module contract it supports, for example `1.0`.

The registry pins a tested module version and a compatible contract range.

## 2. Semantic versioning

Use `MAJOR.MINOR.PATCH`.

- **MAJOR**: breaking change to the module's capability contract, request/response schema, permission meaning or data format.
- **MINOR**: backwards-compatible new capability or optional field.
- **PATCH**: backwards-compatible fixes, docs and internal changes.

Pre-1.0 modules may use `0.x.y`; breaking changes still increment the minor version and are documented. A module is not proposed for central integration as stable until it reaches `1.0.0` and passes Stage C verification.

## 3. Common contract versioning

- Contract version is separate from the module version.
- Breaking contract change: `1.x` to `2.0`.
- Additive optional change: `1.0` to `1.1`.
- Every module's `/capabilities` declares its contract major and minor.
- A module must reject or declare unsupported contract major versions at registration.
- The central registry entry declares a range such as `>=1.0 <2.0`.
- During a contract major transition, the central platform may support both majors with adapters. It must not silently reinterpret fields.

## 4. Compatibility guarantees

Within one contract major:
- Existing required endpoints stay available.
- Existing request fields keep their meaning.
- New response fields may be added; clients must ignore unknown optional response fields.
- Removing or renaming a field is a breaking change.
- Permission/risk changes are treated as breaking even if the JSON shape is unchanged.
- Error codes stay stable; new codes may be added.

Modules:
- Must run standalone with their declared configuration.
- Must not require a central SKYLAR version.
- May optionally integrate with other modules only through declared contract ranges.

## 5. Release artifacts

Every release includes:
- Git tag `v<module-version>`.
- `CHANGELOG.md` entry with Added, Changed, Fixed, Security and Breaking sections where relevant.
- Updated `VERSION`.
- Dependency lock file.
- Documentation updates.
- Test and contract verification result.
- Security/licence check result.

No binaries or model weights are attached unless separately approved and licence-compatible.

## 6. Release gates

A release is valid only when:
1. Lint/format and type checks pass (where applicable).
2. Unit and contract tests pass offline.
3. Security checks pass: secret scan, dependency audit, no ignored data committed.
4. Standalone clean-clone flow passes for the target platform.
5. Changelog and version are updated.
6. For `1.0.0` or a new major, Stage C verification is recorded.

## 7. Central pinning

The central `skylar` config records:

```yaml
module: example
module_version: "1.2.0"
contract: ">=1.0 <2.0"
verified_on: "2026-12-16"
```

Upgrade process:
1. Read the module changelog and breaking notes.
2. Check the contract range.
3. Run the central compatibility tests against the new version.
4. Update the pin in one commit.
5. Keep the previous pin available for rollback.
6. Do not auto-upgrade modules on startup.

## 8. Deprecation policy

- Announce a deprecated capability or field in the changelog and API docs.
- Keep it for at least one minor release or 30 days, whichever is longer, before removal in the next major.
- Security fixes may require faster removal; document the reason and migration path.
- The central platform must stop calling deprecated fields before the removal release.

## 9. Branch and tag practice

- Default branch: `main`.
- Tags: `vMAJOR.MINOR.PATCH`.
- Releases are immutable; fixes get a new patch version.
- Do not rewrite published tags.
- Follow the repository commit rules: small commits, no AI co-author or generated-with trailers.

## 10. Module status labels

Each module documents one of:
- `experimental`: API and data format may change; not for central default.
- `verified`: passes Stage C for a named commit and environment.
- `integrated`: verified and enabled in a pinned central SKYLAR release.
- `deprecated`: no new use; migration path documented.

## 11. Version examples

| Change | Module version | Contract version |
|---|---|---|
| Add optional `language` field to a response | Minor | Same |
| Add a new capability | Minor | Minor optional |
| Rename `/v1/execute` input field | Major | Major |
| Change a capability from `read` to `write` risk | Major | Major |
| Fix a bug without API change | Patch | Same |
| Add module-specific docs or tests | Patch | Same |

## 12. No repository creation yet

This policy is proposed. Creating repositories, tags, packages or releases requires the user's approval after Part 2.
