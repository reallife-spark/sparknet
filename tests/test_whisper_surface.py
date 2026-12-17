"""Boundary tests for SparkNet whisper/Piper voice role packaging (S1).

These tests assert declarative packaging and security boundaries only.
They do not start services, bind ports, or validate real audio devices/models.
"""

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.contract

FABRIC = Path(__file__).resolve().parents[1]
PORTS = FABRIC / "contracts/ports.json"
GOSPORTS = FABRIC / "gospark/spec/sparknet/ports.json"
PAUSE = FABRIC / "sparknet-pause.json"

CASES = [
    {
        "id": "master",
        "role": "peer",
        "root": FABRIC / "master-node",
        "piper_unit": "sparknet-master-piper-worker.service",
        "bridge_unit": "sparknet-master-voice-bridge.service",
        "manifest": FABRIC / "master-node/manifests/whisper-surface.json",
        "env": FABRIC / "master-node/configs/voice/voice.env.example",
    },
    {
        "id": "peer",
        "role": "peer",
        "root": FABRIC / "peer-node",
        "piper_unit": "sparknet-peer-piper-worker.service",
        "bridge_unit": "sparknet-peer-voice-bridge.service",
        "manifest": FABRIC / "peer-node/manifests/whisper-surface.json",
        "env": FABRIC / "peer-node/configs/voice/voice.env.example",
    },
]


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_voice_env_example_is_loopback_and_documents_paths(case):
    text = case["env"].read_text()
    assert "PIPER_ADDR=127.0.0.1:8790" in text
    assert "PIPER_URL=http://127.0.0.1:8790" in text
    assert "WHISPER_BIN=" in text
    assert "WHISPER_MODEL=" in text
    assert "PIPER_BIN=" in text
    assert "PIPER_MODEL=" in text
    assert "0.0.0.0" not in text


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_piper_unit_is_loopback_and_unprivileged(case):
    unit = (case["root"] / "systemd" / case["piper_unit"]).read_text()
    assert "PIPER_ADDR=127.0.0.1:8790" in unit
    assert "ExecStart=/usr/local/libexec/sparknet/sparknet-piper-worker" in unit
    assert "User=sparknet-voice" in unit
    assert "NoNewPrivileges=yes" in unit
    for forbidden in ["0.0.0.0", "signer", "/etc/sparknet/keys", "role-vault", "home-vault", "docker.sock"]:
        assert forbidden not in unit


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_bridge_unit_depends_on_local_piper_and_has_no_authority_mounts(case):
    unit = (case["root"] / "systemd" / case["bridge_unit"]).read_text()
    assert case["piper_unit"] in unit
    assert "PIPER_URL=http://127.0.0.1:8790" in unit
    assert "ExecStart=/usr/local/libexec/sparknet/sparknet-voice-bridge" in unit
    assert "User=sparknet-voice" in unit
    for forbidden in ["0.0.0.0", "signer", "/etc/sparknet/keys", "role-vault", "home-vault", "docker.sock"]:
        assert forbidden not in unit


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_manifest_declares_loopback_no_mounts(case):
    manifest = json.loads(case["manifest"].read_text())
    assert manifest["role"] == case["role"]
    assert manifest["service"] == "voice-bridge"
    assert manifest["mounts"] == []
    piper = manifest["components"]["piper_worker"]
    assert piper["bind"] == "127.0.0.1:8790"
    assert piper["public"] is False
    assert piper["auth"] == "none-loopback-only"
    assert "/var/run/docker.sock" in manifest["forbidden_mounts"]


@pytest.mark.parametrize("path", [PORTS, GOSPORTS])
def test_piper_port_contract_is_loopback_and_honest(path):
    ports = json.loads(path.read_text())["ports"]
    entry = ports["8790"]
    assert entry["service"] == "piper-worker"
    assert entry["binds_to"] == "127.0.0.1"
    assert entry["bound_by"] == "both"
    assert entry["overlay_only"] is True
    assert entry["implementation_state"] == "spec-only"
    assert entry["runtime"] == "not-verifiable-here"
    assert "0.0.0.0" not in json.dumps(entry)


def test_pause_manifest_includes_voice_units_and_no_containers():
    pause = json.loads(PAUSE.read_text())
    agx32 = pause["hosts"]["agx32"]
    agx64 = pause["hosts"]["agx64"]
    for unit in ["sparknet-master-piper-worker.service", "sparknet-master-voice-bridge.service"]:
        assert unit in agx32["system_units"]
    for unit in ["sparknet-peer-piper-worker.service", "sparknet-peer-voice-bridge.service"]:
        assert unit in agx64["system_units"]
    # no voice containers declared
    for host in [agx32, agx64]:
        assert not any("piper" in c or "whisper" in c or "voice" in c for c in host["containers"])


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_rls_ui_voice_wiring_is_default_safe_and_loopback(case):
    wiring = json.loads((case["root"] / "manifests/rls-ui-voice-wiring.json").read_text())
    assert wiring["role"] == case["role"]
    assert wiring["default_safe"] is True
    voice = wiring["voice"]
    assert voice["enabled"] is False
    assert voice["piperUrl"] == "http://127.0.0.1:8790"
    assert voice["capability"] == "voice"
    assert "0.0.0.0" not in json.dumps(wiring)
    assert case["piper_unit"] in wiring["depends_on"]
