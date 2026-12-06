"""Phase 1 smoke test: every workspace package imports and is documented."""

import importlib

import pytest

PACKAGES = ["skylar_agents", "core", "llm", "memory", "research", "tools", "voice"]


@pytest.mark.parametrize("name", PACKAGES)
def test_package_imports(name: str) -> None:
    module = importlib.import_module(name)
    assert module.__doc__, f"{name} needs a docstring explaining its job"


def test_packages_are_distinct_modules() -> None:
    modules = [importlib.import_module(name) for name in PACKAGES]
    assert len({module.__name__ for module in modules}) == len(PACKAGES)
