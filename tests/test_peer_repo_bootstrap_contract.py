"""Contract tests for SparkNet peer-local repo bootstrap over master Gitea.

Distributed git model: peer-local working copy, master-hosted canonical
Gitea remote/issues. No Gitea DB/data-volume sharding. No authority-plane
mounts or public binds.
"""

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.contract

FABRIC = Path(__file__).resolve().parents[1]
ADR = FABRIC / "docs/adr/0023-peer-local-repo-bootstrap.md"
DOC = FABRIC / "docs/agents/peer-repo-bootstrap.md"
PORTS = FABRIC / "contracts/ports.json"
GOSPORTS = FABRIC / "gospark/spec/sparknet/ports.json"
GITEA_SURFACE = FABRIC / "master-node/manifests/gitea-surface.json"


def test_adr_and_doc_exist_and_declare_distributed_git_model():
    for path, needles in [
        (ADR, ["Peer-local repo bootstrap", "distributed git", "Gitea DB/data-volume sharding"]),
        (DOC, ["Peer repo bootstrap", "master-hosted Gitea", "No Gitea DB/internal data-volume sharding"]),
    ]:
        text = path.read_text(encoding="utf-8")
        for needle in needles:
            assert needle in text, f"{path} missing {needle!r}"


def test_contract_keeps_gitea_master_overlay_only():
    surface = json.loads(GITEA_SURFACE.read_text())
    assert surface["bind"] == "10.100.0.1:4230"
    assert surface["public"] is False
    assert surface["mounts"] == []
    for path in [PORTS, GOSPORTS]:
        ports = json.loads(path.read_text())["ports"]
        entry = ports["4230"]
        assert entry["binds_to"] == "10.100.0.1"
        assert entry["bound_by"] == "master"
        assert entry["overlay_only"] is True


def test_contract_forbids_authority_plane_and_public_bind_language():
    text = DOC.read_text(encoding="utf-8").lower()
    for needle in ["no public gitea bind", "no signer keys", "docker.sock", "no secrets in git"]:
        assert needle in text
    for forbidden in ["0.0.0.0:4230", "split gitea database", "shard gitea"]:
        assert forbidden not in text
