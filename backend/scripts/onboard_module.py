"""Stage A-G module onboarding checklist generator.

Usage: python scripts/onboard_module.py <module_id> [--repo path]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

STAGES = [
    ("A", "Contract check", "Validate contracts/modules/v1 compatibility and capability schema."),
    (
        "B",
        "Token mint",
        "Mint a module token and store its SHA-256 hash via POST /api/modules/tokens/rotate.",
    ),
    ("C", "Registry entry", "Add the module to config/modules.yaml with base_url and scopes."),
    ("D", "Health probe", "Confirm /health and /capabilities respond through the central router."),
    ("E", "Capability smoke", "Run one execute call per declared capability."),
    ("F", "Audit review", "Check /api/modules/tokens/audit for the new events."),
    ("G", "Docs", "Record the module in docs/08-modules-and-integration/modules/."),
]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("module_id")
    parser.add_argument("--repo", default=".")
    args = parser.parse_args()
    root = Path(args.repo)
    out = root / "docs" / "onboarding" / f"{args.module_id}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"# Onboarding: {args.module_id}", ""]
    for stage, title, desc in STAGES:
        lines.append(f"- [ ] **{stage}. {title}** — {desc}")
    lines.append("")
    lines.append("## Registry snippet")
    lines.append("```yaml")
    lines.append(f"- id: {args.module_id}")
    lines.append("  enabled: false")
    lines.append("  base_url: http://127.0.0.1:8800")
    lines.append("  scopes: [read]")
    lines.append("```")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"module_id": args.module_id, "checklist": str(out)}))


if __name__ == "__main__":
    main()
