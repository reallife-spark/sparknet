"""Contract tests for the draft peer repo bootstrap script."""

import subprocess
from pathlib import Path

import pytest

pytestmark = pytest.mark.contract

FABRIC = Path(__file__).resolve().parents[1]
SCRIPT = FABRIC / "peer-node/scripts/sparknet-peer-repo-bootstrap.sh"


def test_bootstrap_script_help_and_dry_run():
    help_out = subprocess.check_output(["bash", str(SCRIPT), "--help"], text=True)
    assert "usage:" in help_out
    assert "--apply" in help_out
    out = subprocess.check_output(
        ["bash", str(SCRIPT), "--name", "demo", "--owner", "reallife-spark", "--path", "/srv/sparknet/repos/demo"],
        text=True,
    )
    assert "mode: dry-run" in out
    assert "canonical_origin: http://10.100.0.1:4230/reallife-spark/demo.git" in out
    assert "issue_tracking: master-gitea-canonical" in out
    assert "no-gitea-db-sharding" in out


def test_bootstrap_script_refuses_apply_in_draft_slice():
    proc = subprocess.run(
        [
            "bash",
            str(SCRIPT),
            "--name",
            "demo",
            "--owner",
            "reallife-spark",
            "--path",
            "/srv/sparknet/repos/demo",
            "--apply",
        ],
        text=True,
        capture_output=True,
    )
    assert proc.returncode == 3
    assert "refusing to mutate" in proc.stderr
