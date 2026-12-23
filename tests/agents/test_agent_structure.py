from pathlib import Path

import pytest
import yaml


ROOT = Path(__file__).resolve().parents[2]
AGENTS = ROOT / ".github" / "agents"
TESTS = ROOT / "tests" / "agents"
AGENT_PATHS = sorted(AGENTS.glob("*.agent.md"))


def test_project_agents_exist():
    assert AGENT_PATHS


@pytest.mark.parametrize("agent", AGENT_PATHS, ids=lambda path: path.name)
def test_agent_defers_model_selection_to_client(agent):
    content = agent.read_text(encoding="utf-8")
    delimiter, frontmatter, _ = content.split("---", 2)
    assert not delimiter.strip()
    metadata = yaml.safe_load(frontmatter)
    assert "model" not in metadata
    assert "model-policy" not in metadata


@pytest.mark.parametrize("agent", AGENT_PATHS, ids=lambda path: path.name)
def test_agent_has_matching_scenarios_and_tests(agent):
    directory = TESTS / agent.name.removesuffix(".agent.md")
    assert (directory / "scenario.yaml").is_file()
    assert (directory / "README.md").is_file()
    assert list(directory.glob("test_*.py"))
