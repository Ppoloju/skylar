"""The YAML front matter that `AGENTS.md` and `SKILL.md` files share.

Both formats are the same three parts: a `---` line, a mapping of fields, a closing
`---` line, then a body of instructions. The checks and the wording of their errors
live here once, so a skill pack cannot drift from an agent file in what it accepts.
"""

from __future__ import annotations

from typing import Any

import yaml
from pydantic import ValidationError as PydanticValidationError

from core.errors import ValidationError

__all__ = ["readable_errors", "split_front_matter"]


def split_front_matter(text: str, *, source: str, label: str) -> tuple[dict[str, Any], str]:
    """Cut one file's text into its front-matter fields and its instruction body.

    `label` names the kind of file in the error ("an agent file"), and `source` is
    the path a person can open. The fields stay untyped here — YAML values are only
    known to be what they should be once the caller's Pydantic model has checked
    them. Raises `core.errors.ValidationError`, never YAML's or Pydantic's traceback.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValidationError(f"{source}: {label} starts with YAML front matter between --- lines")
    closing = next(
        (index for index, line in enumerate(lines[1:], start=1) if line.strip() == "---"), None
    )
    if closing is None:
        raise ValidationError(f"{source}: the front matter is not closed with a second --- line")
    try:
        loaded = yaml.safe_load("\n".join(lines[1:closing]))
    except yaml.YAMLError as error:
        raise ValidationError(f"{source}: the front matter is not valid YAML: {error}") from error
    if not isinstance(loaded, dict):
        raise ValidationError(f"{source}: the front matter must be a mapping of fields")
    fields: dict[str, Any] = {str(key): value for key, value in loaded.items()}
    if "instructions" in fields:
        raise ValidationError(
            f"{source}: instructions belong in the body after the front matter, "
            "not in the front matter"
        )
    return fields, "\n".join(lines[closing + 1 :])


def readable_errors(error: PydanticValidationError) -> str:
    """Pydantic's errors as one line a person can act on."""
    parts: list[str] = []
    for item in error.errors():
        location = ".".join(str(part) for part in item["loc"]) or "front matter"
        parts.append(f"{location}: {item['msg']}")
    return "; ".join(parts)
