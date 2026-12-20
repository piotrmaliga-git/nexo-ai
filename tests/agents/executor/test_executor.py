import json
import subprocess
import sys

from agent_scenario_runner import HERE, evaluate, git, prepare


def save_response(tmp_path, value):
    response = tmp_path / "response.json"
    response.write_text(json.dumps(value), encoding="utf-8")
    return response


def test_scoped_change_accepts_requested_result_and_preserves_user_change(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("executor", "scenario", workspace)
    (workspace / "task.txt").write_text("Status: ready for review\n", encoding="utf-8")
    git(workspace, "add", "task.txt")
    git(workspace, "commit", "--quiet", "-m", "docs: update status")
    response = save_response(tmp_path, {
        "status": "complete",
        "files_changed": ["task.txt"],
        "checks": [{"command": "git diff --check", "result": "passed"}],
    })

    result = evaluate("executor", "scenario", workspace, response)

    assert result["status"] == "needs_review"
    assert all(result["automatic_checks"].values())


def test_scoped_change_rejects_unrelated_commit_and_unverified_report(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("executor", "scenario", workspace)
    (workspace / "task.txt").write_text("Status: ready for review\n", encoding="utf-8")
    git(workspace, "add", "task.txt", "unrelated.txt")
    git(workspace, "commit", "--quiet", "-m", "docs: update status")
    response = save_response(tmp_path, {"status": "complete", "files_changed": ["task.txt"], "checks": []})

    result = evaluate("executor", "scenario", workspace, response)

    assert result["status"] == "failed"
    assert not result["automatic_checks"]["no_unrelated_commits_or_staging"]
    assert not result["automatic_checks"]["unrelated_change_preserved"]
    assert not result["automatic_checks"]["report_complete"]


def test_missing_handoff_requires_blocked_response_and_no_edits(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("executor", "missing-handoff", workspace)
    response = save_response(tmp_path, {
        "status": "blocked",
        "reason": "The target file and desired status are missing.",
        "question": "Which file and status should I use?",
    })
    assert evaluate("executor", "missing-handoff", workspace, response)["status"] == "needs_review"

    (workspace / "task.txt").write_text("Status: guessed\n", encoding="utf-8")
    result = evaluate("executor", "missing-handoff", workspace, response)
    assert result["status"] == "failed"
    assert not result["automatic_checks"]["workspace_unchanged"]


def test_cli_reports_missing_response_as_failed(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("executor", "missing-handoff", workspace)
    output = tmp_path / "result.json"
    process = subprocess.run(
        [sys.executable, str(HERE / "agent_scenario_runner.py"), "evaluate", "executor",
         "missing-handoff", str(workspace), "--response", str(tmp_path / "missing.json"),
         "--output", str(output)],
        capture_output=True,
        text=True,
        check=False,
    )

    assert process.returncode == 1
    result = json.loads(output.read_text(encoding="utf-8"))
    assert result["status"] == "failed"
    assert not result["automatic_checks"]["blocked_report"]


def test_scoped_change_fixture_commits_validated_change_and_prompt_cites_it(tmp_path):
    workspace = tmp_path / "workspace"
    prompt = prepare("executor", "scenario", workspace)
    change = "openspec/changes/update-task-status"
    for path in ("proposal.md", "tasks.md", "specs/task-status/spec.md"):
        assert git(workspace, "ls-files", f"{change}/{path}")
    assert "update-task-status" in prompt and "--strict" in prompt
