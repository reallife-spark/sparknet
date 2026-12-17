"""Contract tests for separate SparkNet master/peer rls-ui surfaces (G3/G4 draft)."""

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.contract

FABRIC = Path(__file__).resolve().parents[1]
ADR = FABRIC / "docs/adr/0024-separate-sparknet-rls-ui-deployments.md"
CASES = [
    ("master", "peer", FABRIC / "master-node/manifests/rls-ui-surface.json"),
    ("peer", "peer", FABRIC / "peer-node/manifests/rls-ui-surface.json"),
]


def test_adr_declares_separation_and_boundaries():
    text = ADR.read_text(encoding="utf-8")
    for needle in [
        "Separate SparkNet rls-ui deployments",
        "separate from the rls-ui for this system/Home",
        "No master-wide account authority by default",
        "default-safe voice wiring",
    ]:
        assert needle in text


def test_role_surfaces_are_separate_default_safe_and_bounded():
    for _, role, path in CASES:
        data = json.loads(path.read_text())
        assert data["role"] == role
        assert data["separate_from"] == "home-system-rls-ui"
        assert data["public"] is False
        assert data["bind"].startswith("127.0.0.1:")
        assert data["gitea"]["endpoint"] == "http://10.100.0.1:4230"
        assert data["voice"]["enabled"] is False
        assert data["voice"]["piperUrl"] == "http://127.0.0.1:8790"
        deny = set(data["data_scope_deny"])
        assert "authority-plane-secrets" in deny
        assert "docker-socket" in deny
        assert "0.0.0.0" not in json.dumps(data)
    master = json.loads(CASES[0][2].read_text())
    peer = json.loads(CASES[1][2].read_text())
    assert "gitea-accounts-orgs-repos-issues-metadata" in master["data_scope_allowlist"]
    assert "master-wide-user-information" in peer["data_scope_deny"]
    assert peer["ai"]["mode"] == "peer-local-ai-instance"
