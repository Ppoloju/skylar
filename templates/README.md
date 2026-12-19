# Templates

Starting files for Wave 1A module repositories and for their verification reports.
They are templates, not runnable code in this repository. A new module repository
copies what it needs, replaces the `<...>` placeholders and adds its own code.

| Template | Use |
|---|---|
| [`module-repo/`](module-repo/) | Base files for `skylar-module-<name>`: README identity block, `LICENSE`, `pyproject.toml`, `.env.example`, `.gitignore`, `VERSION`, `CHANGELOG.md`, CI workflow, and the docs pages for security, testing, licences and the standalone CPU demo (`docs/standalone-demo.md`) |
| [`stage-c-report.md`](stage-c-report.md) | The Stage C clean-clone verification report every module fills before integration |

Rules that apply to every module repository are in
`docs/architecture/` (`MODULE_API_STANDARD.md`, `MODULE_SECURITY_STANDARD.md`,
`REPOSITORY_AND_MODULE_STRUCTURE_STANDARD.md`, `MODULE_VERSIONING_AND_RELEASE_POLICY.md`)
and `docs/research/REPOSITORY_STRUCTURE_AND_NAMING_STANDARD.md`.
The frozen HTTP contract and its test kit are in `contracts/modules/v1/`.
