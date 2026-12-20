"""Check that project setup adds Nexo AI routing without disturbing existing instructions."""

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from setup_project import END, ROUTING_BLOCK, START, apply_routing  # noqa: E402


def test_routing_is_added_once_and_preserves_existing_instructions(tmp_path):
    instructions = tmp_path / ".github" / "copilot-instructions.md"
    instructions.parent.mkdir()
    instructions.write_text("# Project rules\n\nUse tabs.\n", encoding="utf-8")

    assert apply_routing(tmp_path)[1]
    assert not apply_routing(tmp_path)[1]
    text = instructions.read_text(encoding="utf-8")
    assert text.startswith("# Project rules\n\nUse tabs.\n\n")
    assert text.count(START) == 1 and text.endswith(ROUTING_BLOCK)


def test_outdated_routing_block_is_replaced_in_place(tmp_path):
    instructions = tmp_path / ".github" / "copilot-instructions.md"
    instructions.parent.mkdir()
    instructions.write_text(f"Before\n{START}\nold routing\n{END}\nAfter\n", encoding="utf-8")

    apply_routing(tmp_path)
    text = instructions.read_text(encoding="utf-8")
    assert "old routing" not in text
    assert text == f"Before\n{ROUTING_BLOCK}After\n"


def test_cli_warns_about_missing_documents_without_initializing_openspec(tmp_path):
    (tmp_path / "docs" / "business").mkdir(parents=True)
    (tmp_path / "docs" / "business" / "goals.md").write_text("# Goals\n", encoding="utf-8")
    process = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "setup_project.py"), str(tmp_path)],
        capture_output=True,
        text=True,
        check=False,
    )

    assert process.returncode == 0, process.stderr
    assert "docs/technical" in process.stdout and "docs/business" not in process.stdout
    assert not (tmp_path / "openspec").exists()
