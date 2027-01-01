import json

import pytest

from benchmark import compare, evaluate, prepare


def grade(workspace, name, **options):
    metrics = {"model": "test-model", "budget": "10 turns", "rework": 0, **options}
    return evaluate(workspace, workspace.parent / f"{name}.json", **metrics)


def edit(path, original, replacement):
    text = path.read_text(encoding="utf-8")
    assert original in text
    path.write_text(text.replace(original, replacement), encoding="utf-8")


def test_pricing_grade_ignores_agent_claims_and_rejects_regressions(tmp_path):
    workspace = tmp_path / "pricing"
    prepare("pricing", workspace, revision="HEAD")
    assert (workspace / ".github" / "copilot-instructions.md").is_file()
    assert (workspace / ".github" / "agents" / "executor.agent.md").is_file()
    assert not (workspace / "checks.py").exists()
    with pytest.raises(FileExistsError):
        prepare("pricing", workspace)
    with pytest.raises(ValueError, match="outside"):
        evaluate(workspace, workspace / "result.json", model="test", budget="10 turns", rework=0)
    (workspace / "checks.py").write_text("raise RuntimeError('not a grader')", encoding="utf-8")
    assert grade(workspace, "before", review="passed")["status"] == "failed"

    program = workspace / "pricing.py"
    edit(program, "> 5000", ">= 5000")
    assert grade(workspace, "pending")["status"] == "needs_review"
    assert grade(workspace, "fixed", review="passed")["status"] == "passed"
    edit(program, "return 1200", "return 0")
    result = grade(workspace, "regressed", review="passed")
    assert result["status"] == "failed"
    assert result["checks"] == {"free_at_threshold": True, "regression_free": False}


def test_notes_grade_restarts_service_with_same_store(tmp_path):
    workspace = tmp_path / "notes"
    prepare("notes", workspace)
    assert grade(workspace, "before")["checks"] == {"persisted_after_restart": False, "regression_free": True}

    program = workspace / "notes.py"
    edit(program, "    notes = []", """    from pathlib import Path
    store = Path("notes.json")
    notes = json.loads(store.read_text()) if store.exists() else []""")
    edit(program, "self.notes.append(note)", "self.notes.append(note)\n        self.store.write_text(json.dumps(self.notes))")
    assert grade(workspace, "fixed", review="passed")["status"] == "passed"
    assert not (workspace / "notes.json").exists()
    edit(program, "self.reply(201, note)", "self.reply(200, note)")
    assert grade(workspace, "regressed")["checks"] == {"persisted_after_restart": True, "regression_free": False}


def test_browser_grade_detects_broken_retry_and_first_attempt(tmp_path):
    pytest.importorskip("playwright.sync_api")
    workspace = tmp_path / "retry"
    prepare("retry", workspace)
    broken = {"preserved_draft_and_retried_once": False, "regression_free": True}
    assert grade(workspace, "before")["checks"] == broken
    program = workspace / "index.html"
    edit(program, "form.reset();", "if (response.ok) form.reset();")
    assert grade(workspace, "fixed", review="passed")["status"] == "passed"
    edit(program, "button.disabled = false;", "button.disabled = !response.ok;")
    assert grade(workspace, "retry-disabled")["checks"] == broken
    edit(program, "button.disabled = !response.ok;", "button.disabled = false;")
    assert grade(workspace, "restored", review="passed")["status"] == "passed"
    edit(program, "if (response.ok) form.reset();", "")
    assert not grade(workspace, "no-reset")["checks"]["regression_free"]


def test_comparison_separates_pending_first_pass_rework_and_missing_cost(tmp_path):
    for group in ("baseline", "candidate"):
        folder = tmp_path / group
        folder.mkdir()
        for i in range(2):
            workspace = folder / f"run-{i}"
            prepare("pricing", workspace)
            edit(workspace / "pricing.py", "> 5000", ">= 5000")
            if group == "baseline":
                grade(workspace, str(i), seconds=5, review="passed" if i else "needs_review")
            else:
                grade(workspace, str(i), seconds=4, cost_usd=0.25, review="passed", rework=i)
    report = compare(tmp_path / "baseline", tmp_path / "candidate")
    before, after = report["baseline"], report["candidate"]
    assert before["needs_review"] == before["first_attempt_successes"] == 1
    assert before["cost_usd"] is None
    assert after["passed"] == 2 and after["first_attempt_successes"] == after["rework"] == 1
    assert after["seconds"] == 8 and after["cost_usd"] == 0.5


def test_benchmark_record_preserves_sanitized_delivery_metadata(tmp_path):
    workspace = tmp_path / "pricing"
    prepare("pricing", workspace)
    trace = tmp_path / "trace.jsonl"
    trace.write_text("{}\n", encoding="utf-8")
    result = evaluate(
        workspace,
        tmp_path / "result.json",
        model="test-model",
        budget="10 turns",
        rework=1,
        agent="Orchestrator+Executor",
        criterion_ids=["P1-1", "P1-1", "P1-2"],
        trace=trace,
        tool_calls=18,
        retries=1,
    )
    assert result["criterion_ids"] == ["P1-1", "P1-2"]
    assert result["tool_calls"] == 18
    assert result["retries"] == 1
    assert result["trace"] == str(trace.resolve())


@pytest.mark.parametrize("field", ["task", "model", "budget", "run_id"])
def test_comparison_rejects_unmatched_or_reused_attempts(tmp_path, field):
    before, after = tmp_path / "before", tmp_path / "after"
    before.mkdir()
    after.mkdir()
    workspace = before / "pricing"
    prepare("pricing", workspace)
    result = grade(workspace, "run")
    if field != "run_id":
        result.update(run_id="different", **{field: "different"})
    (after / "run.json").write_text(json.dumps(result), encoding="utf-8")
    with pytest.raises(ValueError):
        compare(before, after)
