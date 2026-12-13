"""Phase 3.8: a tool declares its name, schema and risk before it can be called."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import BaseModel

from core.errors import ToolError, ValidationError
from tools.registry import Tool, ToolRegistry
from tools.types import RiskLevel


class GreetInput(BaseModel):
    name: str


class HelloTool(Tool):
    name = "hello"
    description = "Say hello to one person."
    risk = RiskLevel.READ
    input_model = GreetInput

    async def run(self, arguments: dict[str, Any]) -> str:
        return f"hello {arguments['name']}"


class UnvalidatedTool(Tool):
    name = "no_input"
    risk = RiskLevel.READ

    async def run(self, arguments: dict[str, Any]) -> str:
        return f"got {sorted(arguments)}"


def test_spec_describes_the_tool_and_its_schema() -> None:
    spec = HelloTool().spec()

    assert spec.name == "hello"
    assert spec.risk is RiskLevel.READ
    assert spec.description
    assert spec.input_schema["required"] == ["name"]


def test_a_tool_without_an_input_model_takes_an_empty_object() -> None:
    spec = UnvalidatedTool().spec()

    assert spec.input_schema["properties"] == {}


def test_register_then_look_up_by_name() -> None:
    registry = ToolRegistry()
    tool = HelloTool()

    registry.register(tool)

    assert registry.get("hello") is tool
    assert "hello" in registry
    assert len(registry) == 1
    assert registry.names() == ("hello",)
    assert [spec.name for spec in registry.specs()] == ["hello"]


def test_a_duplicate_name_is_refused() -> None:
    registry = ToolRegistry()
    registry.register(HelloTool())

    with pytest.raises(ValidationError):
        registry.register(HelloTool())


def test_an_unnamed_tool_is_refused() -> None:
    class Nameless(Tool):
        name = "  "
        risk = RiskLevel.READ

        async def run(self, arguments: dict[str, Any]) -> str:
            return ""

    with pytest.raises(ValidationError):
        ToolRegistry().register(Nameless())


def test_unknown_tool_error_lists_what_is_registered() -> None:
    registry = ToolRegistry()
    registry.register(HelloTool())

    with pytest.raises(ToolError) as caught:
        registry.get("missing")

    assert "hello" in str(caught.value)


def test_input_is_validated_and_normalised() -> None:
    registry = ToolRegistry()
    registry.register(HelloTool())

    assert registry.validate("hello", {"name": "Ada"}) == {"name": "Ada"}

    with pytest.raises(ValidationError):
        registry.validate("hello", {})


async def test_a_tool_runs_with_validated_arguments() -> None:
    tool = HelloTool()

    output = await tool.run(tool.validate_input({"name": "Ada"}))

    assert output == "hello Ada"


def test_an_empty_registry_has_no_tools() -> None:
    registry = ToolRegistry()

    assert len(registry) == 0
    assert registry.names() == ()
    assert registry.specs() == ()

    with pytest.raises(ToolError):
        registry.get("anything")
