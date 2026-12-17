"""Regenerate the per-tool copies of AGENTS.md, or check them for drift.

One source, many outputs (idea/part-07, Section 19.2): AGENTS.md is written by
hand; every other rules file is generated from it, so a rule change lands
everywhere at once instead of drifting apart.

    python scripts/sync_agent_rules.py          # write the files
    python scripts/sync_agent_rules.py --check  # exit 1 if any file drifted

The script uses only the standard library and must run from the repository
root, which it finds by walking up from its own location.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "AGENTS.md"

_LINK = re.compile(r"\]\(([^)\s]+)\)")


def _fix_links(markdown: str, dest: Path) -> str:
    """Rewrite root-relative Markdown links so they resolve from `dest`'s folder."""

    def repl(match: re.Match[str]) -> str:
        url = match.group(1)
        if ":" in url.split("#", 1)[0] or url.startswith(("#", "/")):
            return match.group(0)
        path_part, _, frag = url.partition("#")
        target = (ROOT / path_part).resolve()
        try:
            rel = target.relative_to(ROOT).as_posix()
        except ValueError:
            return match.group(0)
        if not (ROOT / rel).exists():
            return match.group(0)
        depth = len(dest.parent.relative_to(ROOT).parts)
        prefix = "../" * depth
        return f"]({prefix}{rel}{'#' + frag if frag else ''})"

    return _LINK.sub(repl, markdown)


def _targets() -> dict[Path, str]:
    agents = SOURCE.read_text(encoding="utf-8")
    raw = {
        # Freebuff reads a plain knowledge file.
        ROOT / "knowledge.md": agents,
        # Antigravity gets a pointer, not a second copy to keep in sync.
        ROOT / "GEMINI.md": (
            "# SKYLAR\n\n"
            "This repository's rules live in [AGENTS.md](AGENTS.md). "
            "Read it first and follow it exactly.\n"
        ),
        # Cursor rules carry front matter; alwaysApply makes it unconditional.
        ROOT / ".cursor" / "rules" / "skylar.mdc": (
            "---\ndescription: SKYLAR project rules\nalwaysApply: true\n---\n\n" + agents
        ),
        # Devin rules use the same always-on trigger.
        ROOT / ".devin" / "rules" / "skylar.md": "---\ntrigger: always_on\n---\n\n" + agents,
        # VS Code Copilot reads one instructions file at the root.
        ROOT / ".github" / "copilot-instructions.md": agents,
    }
    return {path: _fix_links(content, path) for path, content in raw.items()}


def main() -> int:
    check = "--check" in sys.argv[1:]
    drifted: list[str] = []

    for path, content in _targets().items():
        rel = path.relative_to(ROOT)
        if check:
            if not path.is_file() or path.read_text(encoding="utf-8") != content:
                drifted.append(str(rel))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            print(f"wrote {rel}")

    if check:
        if drifted:
            for rel in drifted:
                print(f"drifted: {rel}", file=sys.stderr)
            print("Run `python scripts/sync_agent_rules.py` to regenerate.", file=sys.stderr)
            return 1
        print("agent rules files are in sync")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
