"""The SearXNG launcher's two pure helpers: the settings file and the extract."""

from __future__ import annotations

import importlib.util
import sys
import zipfile
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))


def _script() -> ModuleType:
    spec = importlib.util.spec_from_file_location("searxng_script", SCRIPTS / "searxng.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_the_settings_file_stays_local_and_turns_json_on() -> None:
    text = _script().settings_text("test-secret")

    assert "use_default_settings: true" in text
    assert 'bind_address: "127.0.0.1"' in text
    assert 'secret_key: "test-secret"' in text
    # Without `json` in the formats the API answers 403, the bug setup/searxng.md records.
    assert "search:" in text
    assert "    - json" in text
    # No Valkey: it is what pulls in the Unix-only `pwd` call on the failure path.
    assert "  url: false" in text


def test_the_settings_file_uses_the_configured_port() -> None:
    module = _script()

    assert f"  port: {module.PORT}" in module.settings_text("test-secret")


def test_safe_extract_skips_names_windows_cannot_create(tmp_path: Path) -> None:
    archive = tmp_path / "source.zip"
    with zipfile.ZipFile(archive, "w") as bundle:
        bundle.writestr("searxng-master/searx/webapp.py", "print('ok')")
        bundle.writestr("searxng-master/utils/templates/etc/nginx/searxng.conf:socket", "listen")

    kept, skipped = _script().safe_extract(archive, tmp_path / "out")

    assert (kept, skipped) == (1, 1)
    assert (tmp_path / "out" / "searxng-master" / "searx" / "webapp.py").exists()
    assert not any(":" in path.name for path in (tmp_path / "out").rglob("*"))
