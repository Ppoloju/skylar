"""Where tools are registered and looked up by name.

A tool declares its name, description, risk level and input model before it can
be called. The input model does double duty: it validates the arguments and it
produces the JSON schema shown to the model, so the two can never drift apart.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping, Sequence
from typing import Any, ClassVar

from pydantic import BaseModel
from pydantic import ValidationError as PydanticValidationError

from core.errors import ToolError, ValidationError
from tools.types import RiskLevel, ToolSpec, ToolTaint

__all__ = ["Tool", "ToolRegistry"]


class Tool(ABC):
    """One capability. Subclasses declare what they are; the registry does the rest."""

    name: ClassVar[str]
    description: ClassVar[str] = ""
    # Anything unset is read-only. A tool must ask for more risk explicitly.
    risk: ClassVar[RiskLevel] = RiskLevel.READ
    # `None` means "no arguments". Otherwise a Pydantic model validates the input.
    input_model: ClassVar[type[BaseModel] | None] = None
    # True when `run` returns an `UntrustedText` fence itself, so the agent loop
    # passes it through instead of fencing it a second time. Such a tool has to
    # bound its own output, which `open_url` does.
    output_is_quoted: ClassVar[bool] = False
    # What its output is, for the lethal-trio guard: private data, untrusted
    # text, or a way out. Read-only tools say `none` when their text is harmless.
    taint: ClassVar[ToolTaint] = ToolTaint.NONE

    @classmethod
    def spec(cls) -> ToolSpec:
        """The safe description of this tool: no code, no side effects."""
        schema: dict[str, Any] = (
            cls.input_model.model_json_schema()
            if cls.input_model is not None
            else {"type": "object", "properties": {}, "additionalProperties": False}
        )
        return ToolSpec(
            name=cls.name,
            description=cls.description,
            risk=cls.risk,
            input_schema=schema,
        )

    @classmethod
    def validate_input(cls, arguments: Mapping[str, Any]) -> dict[str, Any]:
        """Normalise arguments through the input model, or say exactly what is wrong."""
        if cls.input_model is None:
            return dict(arguments)
        try:
            model = cls.input_model.model_validate(dict(arguments))
        except PydanticValidationError as error:
            count = error.error_count()
            raise ValidationError(f"{cls.name}: {count} invalid argument(s)") from error
        return model.model_dump()

    def guard(self, arguments: Mapping[str, Any]) -> None:
        """Refuse arguments that no approval may make acceptable.

        Called by the permission gate before its policy, so a call that can never
        be allowed is never even offered for approval. Raise `PermissionDenied`:
        that is a refusal, not a failure. The default accepts everything, because
        a tool that cannot name a forbidden input should not pretend to.
        """
        del arguments

    @abstractmethod
    async def run(self, arguments: dict[str, Any]) -> str:
        """Do the work and return text for the model. Raising means the call failed.

        Whatever this returns is quoted data once it reaches a prompt: ordinarily
        the loop fences it, and with `output_is_quoted` the tool has done so.
        """


class ToolRegistry:
    """A name-to-tool map that refuses ambiguity.

    Small on purpose: a duplicate name is a programming error, not a preference,
    so it raises instead of silently replacing the first tool.
    """

    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        if not tool.name.strip():
            raise ValidationError("a tool needs a non-empty name")
        if tool.name in self._tools:
            raise ValidationError(f"duplicate tool name {tool.name!r}")
        self._tools[tool.name] = tool

    def register_all(self, tools: Sequence[Tool]) -> None:
        for tool in tools:
            self.register(tool)

    def get(self, name: str) -> Tool:
        try:
            return self._tools[name]
        except KeyError:
            known = ", ".join(self.names()) or "none"
            raise ToolError(f"unknown tool {name!r}; registered: {known}", tool=name) from None

    def validate(self, name: str, arguments: Mapping[str, Any]) -> dict[str, Any]:
        """The tool's own validation, looked up by name."""
        return self.get(name).validate_input(arguments)

    def names(self) -> tuple[str, ...]:
        return tuple(sorted(self._tools))

    def specs(self) -> tuple[ToolSpec, ...]:
        return tuple(self._tools[name].spec() for name in self.names())

    def __contains__(self, name: object) -> bool:
        return isinstance(name, str) and name in self._tools

    def __len__(self) -> int:
        return len(self._tools)
