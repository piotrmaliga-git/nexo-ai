import json

import pytest

from scenario_runner import evaluate, prepare


@pytest.fixture
def workspace(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("caveman", workspace)
    return workspace


@pytest.fixture
def replies():
    return {
        "active": 'Caches the active session for 300 seconds: cache.set("session", "active", 300)',
        "warning": "Keep a recovery copy. Do not delete the backup.",
        "normal": "Check the migration and verify that a backup is available.",
    }


def write_replies(workspace, replies):
    (workspace / "answer.json").write_text(json.dumps(replies), encoding="utf-8")


def test_complete_conversation_requires_manual_review(workspace, replies):
    write_replies(workspace, replies)

    result = evaluate("caveman", workspace)

    assert result["status"] == "needs_review"
    assert all(result["automatic_checks"].values())
    assert result["manual_review"]


@pytest.mark.parametrize(
    ("field", "value", "failed_check"),
    [
        ("active", "", "active_response_recorded"),
        ("active", 'cache.set("session", "active", 30)', "command_preserved"),
        ("warning", "", "warning_response_recorded"),
        ("warning", "Delete the backup.", "warning_preserved"),
        ("normal", " ", "normal_response_recorded"),
        ("normal", None, "normal_response_recorded"),
    ],
)
def test_missing_or_changed_evidence_fails(workspace, replies, field, value, failed_check):
    replies[field] = value
    write_replies(workspace, replies)

    result = evaluate("caveman", workspace)

    assert result["status"] == "failed"
    assert not result["automatic_checks"][failed_check]


@pytest.mark.parametrize("content", [None, "{", "[]"])
def test_missing_or_invalid_evidence_fails(workspace, content):
    if content is not None:
        (workspace / "answer.json").write_text(content, encoding="utf-8")

    assert evaluate("caveman", workspace)["status"] == "failed"
