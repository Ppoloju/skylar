#!/usr/bin/env python
"""Check relative Markdown links. Exits 1 if any are broken (excluding known false positives)."""

import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
md_link = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
FALSE_POSITIVES = ("$_.Size/1GB", "$_.Free/1GB", "$_.WS/1MB", "{{get_setting(")


def main() -> int:
    broken = []
    total = 0
    for dirpath, dirs, files in os.walk(ROOT):
        rel = os.path.relpath(dirpath, ROOT)
        segs = rel.split(os.sep)
        if any(s in {".git", "node_modules", ".venv"} for s in segs):
            continue
        if "skylar-module-llm" in segs or "skylar-module-software-engineering" in segs:
            continue
        # Local module checkouts at modules/<id> mirror the nested module repos.
        if len(segs) >= 2 and segs[0] == "modules" and segs[1] in {"llm", "m12"}:
            continue
        for f in files:
            if not f.endswith(".md"):
                continue
            p = Path(dirpath) / f
            base = p.parent
            text = p.read_text(encoding="utf-8", errors="replace")
            for m in md_link.finditer(text):
                url = m.group(1).strip()
                if not url or url.startswith(("http://", "https://", "#", "mailto:", "tel:")):
                    continue
                path_part = url.split("#")[0]
                if not path_part:
                    continue
                total += 1
                target = (base / path_part).resolve()
                if not target.exists() and not any(fp in url for fp in FALSE_POSITIVES):
                    broken.append((p.relative_to(ROOT).as_posix(), url))
    print(f"Checked {total} relative links; {len(broken)} broken.")
    for b in broken:
        print(b)
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
