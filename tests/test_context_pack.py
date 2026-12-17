"""The generated operating context is present, current and loaded everywhere."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from sparknet_loader import load_by_path

pytestmark = pytest.mark.unit


REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "sparknet-context-pack.py"
SCOPES = {
    "fabric": REPO_ROOT,
    "peer": REPO_ROOT / "peer-node",
    "master": REPO_ROOT / "master-node",
}


def _load() -> object:
    return load_by_path("sparknet_context_pack_test", SCRIPT)


def test_the_check_command_is_current_for_every_scope() -> None:
    module = _load()
    for role, root in SCOPES.items():
        assert module.main(["--root", str(root), "--role", role, "--check"]) == 0


def test_every_scope_has_the_required_sections_and_no_secret_or_host_path() -> None:
    for role, root in SCOPES.items():
        text = (root / "CONTEXT.md").read_text(encoding="utf-8")
        assert f"role: {role}" in text
        assert "generated: true" in text
        assert "source_sha256:" in text
        assert "Authority in one paragraph" in text
        assert "Knowledge rules" in text
        assert "Self-healing rules" in text
        portable = text.replace("/mnt/knowledge/home/", "HOME/")
        assert "/mnt/knowledge" not in portable, (
            f"{role} context hard-codes a development path outside the Home boundary"
        )
        assert "BEGIN PRIVATE KEY" not in text
        assert "sk-" not in text
        assert len(text.splitlines()) <= 160


def test_the_consumers_all_name_the_context_pack() -> None:
    for rel in ("opencode.json", "peer-node/opencode.json", "master-node/opencode.json"):
        config = json.loads((REPO_ROOT / rel).read_text(encoding="utf-8"))
        assert "CONTEXT.md" in config["instructions"], rel
    admin = json.loads((REPO_ROOT / "master-node" / "configs" / "admin-surface" / "opencode.json").read_text())
    assert "CONTEXT.md" in admin["instructions"]
    rag = (REPO_ROOT / "scripts" / "sparknet-rag-corpus.py").read_text()
    assert '"CONTEXT.md"' in rag
    provisioner = (REPO_ROOT / "peer-node" / "services" / "sparknet-vault-provisioner.py").read_text()
    assert '"CONTEXT.md"' in provisioner
    entrypoint = (REPO_ROOT / "spark-entrypoint.py").read_text()
    assert "CONTEXT.md" in entrypoint


def test_the_pack_does_not_duplicate_live_state() -> None:
    text = (REPO_ROOT / "peer-node" / "CONTEXT.md").read_text(encoding="utf-8")
    assert "Deployment-specific state belongs" not in text
    assert "current: " not in text
    assert "agx64" not in text and "MEMORY.md" in text, (
        "the peer context points at MEMORY for host state instead of hard-coding it"
    )


def _generator_scope(tmp_path: Path) -> tuple[Path, Path]:
    root = tmp_path / "fabric"
    (root / "contracts").mkdir(parents=True)
    for rel in ("MISSION.md", "INTENT.md", "AGENTS.md", "contracts/knowledge-flow.md"):
        (root / rel).write_text(f"# {rel}\n", encoding="utf-8")
    script = tmp_path / "scripts" / "sparknet-context-pack.py"
    script.parent.mkdir()
    script.write_text(SCRIPT.read_text(encoding="utf-8"), encoding="utf-8")
    return root, script


def test_editing_the_generator_without_regenerating_fails_the_check(tmp_path: Path) -> None:
    root, script = _generator_scope(tmp_path)
    before = load_by_path(f"pack_before_{tmp_path.name}", script)
    assert before.main(["--root", str(root), "--role", "fabric"]) == 0
    assert before.main(["--root", str(root), "--role", "fabric", "--check"]) == 0

    with script.open("a", encoding="utf-8") as handle:
        handle.write("\n# generator provenance marker\n")
    after = load_by_path(f"pack_after_{tmp_path.name}", script)
    assert after.main(["--root", str(root), "--role", "fabric", "--check"]) == 1


def test_regenerating_after_a_generator_edit_clears_the_check(tmp_path: Path) -> None:
    root, script = _generator_scope(tmp_path)
    initial = load_by_path(f"pack_regen_before_{tmp_path.name}", script)
    assert initial.main(["--root", str(root), "--role", "fabric"]) == 0

    with script.open("a", encoding="utf-8") as handle:
        handle.write("\n# generator provenance marker\n")
    edited = load_by_path(f"pack_regen_after_{tmp_path.name}", script)
    assert edited.main(["--root", str(root), "--role", "fabric", "--check"]) == 1
    assert edited.main(["--root", str(root), "--role", "fabric"]) == 0
    assert edited.main(["--root", str(root), "--role", "fabric", "--check"]) == 0


def test_a_write_failure_reports_cleanly(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root, script = _generator_scope(tmp_path)
    module = load_by_path(f"pack_write_{tmp_path.name}", script)
    target = tmp_path / "missing" / "CONTEXT.md"
    assert module.main(["--root", str(root), "--role", "fabric", "--out", str(target)]) == 1
    captured = capsys.readouterr()
    assert "sparknet-context-pack: cannot write" in captured.err
    assert "Traceback" not in captured.err


def test_every_home_pointer_in_the_context_resolves() -> None:
    text = (REPO_ROOT / "CONTEXT.md").read_text(encoding="utf-8")
    pointers = re.findall(r"`(\.\./home/[^`]+)`", text)
    assert pointers, "the fabric context must point at the Home Repo"
    assert all(pointer.startswith("../home/") for pointer in pointers)
    # A standalone clone (CI) has no sibling Home Repo; check resolution only
    # where Home is checked out beside this repo.
    if (REPO_ROOT / "../home").is_dir():
        missing = [pointer for pointer in pointers if not (REPO_ROOT / pointer).exists()]
        assert not missing, f"fabric context points at files that do not exist: {missing}"


def test_the_fabric_context_names_the_knowledge_repo_index_as_canonical() -> None:
    text = (REPO_ROOT / "CONTEXT.md").read_text(encoding="utf-8")
    assert "../home/00_System/gitea-index.md" in text
    assert "local-sparknet.md" not in text


def test_the_charter_and_index_name_the_same_canonical_home_index() -> None:
    for rel in ("AGENTS.md", "index.md"):
        text = (REPO_ROOT / rel).read_text(encoding="utf-8")
        assert "00_System/gitea-index.md" in text, rel
        assert "/mnt/nvme" in text, f"{rel} must distinguish the /mnt/nvme map"
