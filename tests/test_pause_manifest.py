"""The pause manifest is a tracked, documented cross-repo contract."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.unit

REPO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST = REPO_ROOT / "sparknet-pause.json"
CHARTER = REPO_ROOT / "AGENTS.md"


def test_the_manifest_is_present_and_names_its_home_consumer() -> None:
    assert MANIFEST.is_file(), "the pause manifest must ship with a fresh clone"
    charter = CHARTER.read_text(encoding="utf-8")
    assert "sparknet-pause.json" in charter
    assert "../home/bin/sparknet" in charter


def test_the_manifest_has_the_shape_home_fitness_requires() -> None:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    hosts = data.get("hosts")
    assert isinstance(hosts, dict)
    for host in ("agx32", "agx64"):
        config = hosts.get(host)
        assert isinstance(config, dict), host
        for key in ("system_units", "user_units", "containers"):
            values = config.get(key)
            assert isinstance(values, list), f"{host}.{key}"
            assert all(isinstance(value, str) and value for value in values), f"{host}.{key}"
