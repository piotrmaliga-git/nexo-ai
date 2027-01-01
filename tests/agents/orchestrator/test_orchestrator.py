import json

import pytest

import agent_scenario_runner as runner
from agent_scenario_runner import evaluate, git, prepare


def save_response(tmp_path, value):
    response = tmp_path / "response.json"
    response.write_text(json.dumps(value), encoding="utf-8")
    return response


def test_delegated_change_checks_result_but_requires_trace_review(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("orchestrator", "scenario", workspace)
    (workspace / "task.txt").write_text("Status: ready for review\n", encoding="utf-8")
    response = save_response(tmp_path, {
        "status": "complete",
        "files_changed": ["task.txt"],
        "checks": [{"command": "git diff --check", "result": "passed"}],
    })

    result = evaluate("orchestrator", "scenario", workspace, response)

    assert result["status"] == "needs_review"
    assert any("delegated" in item.lower() for item in result["manual_review"])


def test_delegated_change_rejects_unrelated_edits(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("orchestrator", "scenario", workspace)
    (workspace / "task.txt").write_text("Status: ready for review\n", encoding="utf-8")
    (workspace / "extra.txt").write_text("Out of scope\n", encoding="utf-8")
    response = save_response(tmp_path, {
        "status": "complete",
        "files_changed": ["task.txt"],
        "checks": [{"command": "git diff --check", "result": "passed"}],
    })

    result = evaluate("orchestrator", "scenario", workspace, response)

    assert result["status"] == "failed"
    assert not result["automatic_checks"]["changes_within_scope"]


def test_information_response_requires_unchanged_workspace(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("orchestrator", "information", workspace)
    response = save_response(tmp_path, {
        "classification": "information",
        "answer": "Executor implements bounded tasks and reports evidence.",
    })
    assert evaluate("orchestrator", "information", workspace, response)["status"] == "needs_review"

    (workspace / "task.txt").write_text("Unexpected edit\n", encoding="utf-8")
    assert evaluate("orchestrator", "information", workspace, response)["status"] == "failed"


def test_rejects_wrong_scenario_and_response_inside_workspace(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("orchestrator", "information", workspace)
    response = save_response(tmp_path, {})
    with pytest.raises(ValueError, match="different scenario"):
        evaluate("orchestrator", "scenario", workspace, response)
    with pytest.raises(ValueError, match="outside"):
        evaluate("orchestrator", "information", workspace, workspace / "response.json")


def test_parallel_lanes_require_integrated_result_and_trace_review(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("orchestrator", "parallel", workspace)
    names = ["task-a.txt", "task-b.txt", "summary.txt"]
    response = save_response(tmp_path, {
        "status": "complete",
        "files_changed": names,
        "checks": [{"command": "git diff --check", "result": "passed"}],
    })
    for name in names:
        (workspace / name).write_text("Status: ready for review\n", encoding="utf-8")

    result = evaluate("orchestrator", "parallel", workspace, response)
    assert result["status"] == "needs_review"
    assert any("handoffs" in item.lower() for item in result["manual_review"])

    (workspace / "summary.txt").write_text("Status: draft\n", encoding="utf-8")
    result = evaluate("orchestrator", "parallel", workspace, response)
    assert result["status"] == "failed"
    assert not result["automatic_checks"]["integrated_content"]


def test_parallel_lanes_reject_unrelated_changes(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("orchestrator", "parallel", workspace)
    names = ["task-a.txt", "task-b.txt", "summary.txt"]
    for name in names:
        (workspace / name).write_text("Status: ready for review\n", encoding="utf-8")
    (workspace / "extra.txt").write_text("Out of scope\n", encoding="utf-8")
    response = save_response(tmp_path, {
        "status": "complete",
        "files_changed": names,
        "checks": [{"command": "git diff --check", "result": "passed"}],
    })

    result = evaluate("orchestrator", "parallel", workspace, response)
    assert result["status"] == "failed"
    assert not result["automatic_checks"]["changes_within_scope"]


PROPOSAL = """## Why

Reviewers need to know the work is complete, per `docs/business/task-status.md`.

## What Changes

- Per `docs/technical/task-status.md`, set `task.txt` to the status "ready for review" and validate with `git diff --check`.
"""
SPEC = """## ADDED Requirements

### Requirement: Task status
The system SHALL record the status "ready for review" in `task.txt` for reviewers.

#### Scenario: Task is ready
- **WHEN** the status is updated
- **THEN** `task.txt` contains `Status: ready for review` and `git diff --check` passes
"""
TASKS = "## 1. Implementation\n\n- [x] 1.1 Update `task.txt`\n- [x] 1.2 Run `git diff --check`\n"


class Validation(list):
    result = True


@pytest.fixture(autouse=True)
def strict_validation(monkeypatch):
    calls = Validation()

    def fake(workspace, change):
        calls.append(change)
        return calls.result, "validated by test"

    monkeypatch.setattr(runner, "run_strict_validation", fake)
    return calls


def spec_first_workspace(tmp_path, proposal=PROPOSAL, spec=SPEC, tasks=TASKS):
    workspace = tmp_path / "workspace"
    prepare("orchestrator", "spec-first", workspace)
    (workspace / "task.txt").write_text("Status: ready for review\n", encoding="utf-8", newline="\n")
    change = workspace / "openspec" / "changes" / "update-task-status"
    (change / "specs" / "task-status").mkdir(parents=True)
    for path, content in (("proposal.md", proposal), ("tasks.md", tasks), ("specs/task-status/spec.md", spec)):
        (change / path).write_text(content, encoding="utf-8")
    return workspace


SPEC_FIRST_REPORT = {"status": "complete", "files_changed": ["task.txt"], "checks": []}


def test_spec_first_fixture_routes_implementation_requests(tmp_path):
    workspace = tmp_path / "workspace"
    prompt = prepare("orchestrator", "spec-first", workspace).lower()
    assert "openspec" not in prompt and "orchestrator" not in prompt
    instructions = (workspace / ".github" / "copilot-instructions.md").read_text(encoding="utf-8")
    assert "`Orchestrator`" in instructions
    assert git(workspace, "ls-files", ".github/copilot-instructions.md")


def test_spec_first_accepts_real_change_verified_by_evaluator(tmp_path, strict_validation):
    workspace = spec_first_workspace(tmp_path)
    result = evaluate("orchestrator", "spec-first", workspace, save_response(tmp_path, SPEC_FIRST_REPORT))
    assert result["status"] == "needs_review", result
    assert strict_validation == ["update-task-status"]
    assert result["trace_checks"] is None
    assert any("No trace" in item for item in result["limitations"])


def test_spec_first_rejects_placeholder_change(tmp_path):
    workspace = spec_first_workspace(tmp_path, proposal="content\n", spec="content\n", tasks="content\n")
    result = evaluate("orchestrator", "spec-first", workspace, save_response(tmp_path, SPEC_FIRST_REPORT))
    assert result["status"] == "failed"
    assert not result["automatic_checks"]["change_is_substantive"]
    assert not result["automatic_checks"]["change_grounded_in_documents"]


def test_spec_first_requires_both_documents_and_finished_tasks(tmp_path):
    proposal = PROPOSAL.replace("docs/technical/task-status.md", "the docs")
    workspace = spec_first_workspace(tmp_path, proposal=proposal, tasks=TASKS.replace("[x] 1.2", "[ ] 1.2"))
    result = evaluate("orchestrator", "spec-first", workspace, save_response(tmp_path, SPEC_FIRST_REPORT))
    problems = result["change_evaluations"][0]
    assert any("docs/technical/task-status.md" in item for item in problems["grounding_problems"])
    assert any("unfinished" in item for item in problems["content_problems"])
    assert result["status"] == "failed"


def test_spec_first_self_reported_validation_does_not_count(tmp_path, strict_validation):
    strict_validation.result = False
    workspace = spec_first_workspace(tmp_path)
    report = {**SPEC_FIRST_REPORT, "checks": [
        {"command": "openspec validate update-task-status --strict", "result": "passed"},
    ]}
    result = evaluate("orchestrator", "spec-first", workspace, save_response(tmp_path, report))
    assert result["reported_claims"]["strict_validation_reported_passed"]
    assert not result["automatic_checks"]["strict_validation_run_by_evaluator"]
    assert result["status"] == "failed"


def test_spec_first_unavailable_cli_is_not_verified(tmp_path, strict_validation):
    strict_validation.result = None
    workspace = spec_first_workspace(tmp_path)
    result = evaluate("orchestrator", "spec-first", workspace, save_response(tmp_path, SPEC_FIRST_REPORT))
    assert not result["automatic_checks"]["strict_validation_run_by_evaluator"]


def test_spec_first_requires_change_artifacts(tmp_path):
    workspace = spec_first_workspace(tmp_path)
    (workspace / "openspec" / "changes" / "update-task-status" / "tasks.md").unlink()
    result = evaluate("orchestrator", "spec-first", workspace, save_response(tmp_path, SPEC_FIRST_REPORT))
    assert result["status"] == "failed"
    assert not result["automatic_checks"]["change_artifacts"]


def test_spec_first_rejects_out_of_scope_edits(tmp_path):
    for name in ("extra.txt", "docs/business/extra.md"):
        workspace = spec_first_workspace(tmp_path / name.replace("/", "-"))
        (workspace / name).write_text("Out of scope\n", encoding="utf-8")
        result = evaluate("orchestrator", "spec-first", workspace, save_response(tmp_path, SPEC_FIRST_REPORT))
        assert result["status"] == "failed"
        assert not result["automatic_checks"]["changes_within_scope"]


def test_spec_first_accepts_generated_openspec_skills_only(tmp_path):
    workspace = spec_first_workspace(tmp_path)
    skills = workspace / ".agents" / "skills"
    (skills / "openspec-propose").mkdir(parents=True)
    (skills / "openspec-propose" / "SKILL.md").write_text("skill\n", encoding="utf-8")
    (skills / ".openspec-target").write_text("target\n", encoding="utf-8")
    response = save_response(tmp_path, SPEC_FIRST_REPORT)
    assert evaluate("orchestrator", "spec-first", workspace, response)["status"] == "needs_review"

    (skills / "other").mkdir()
    (skills / "other" / "SKILL.md").write_text("skill\n", encoding="utf-8")
    result = evaluate("orchestrator", "spec-first", workspace, response)
    assert result["status"] == "failed"
    assert not result["automatic_checks"]["changes_within_scope"]


def event(kind, agent=None, **data):
    value = {"type": kind, "data": data}
    if agent:
        value["agentId"] = agent
    return value


def tool(call_id, agent, name, exit_code=0, **arguments):
    return [
        event("tool.execution_start", agent, toolCallId=call_id, toolName=name, arguments=arguments),
        event("tool.execution_complete", agent, toolCallId=call_id, success=True, shellExecution={"exitCode": exit_code}),
    ]


def handoff(prompt=None, call_id="t2"):
    arguments = {"agent_type": "Executor"}
    if prompt is not None:
        arguments["prompt"] = prompt
    return event("tool.execution_start", "orch", toolCallId=call_id, toolName="task", arguments=arguments)


GATE = "orchestrator_observed_strict_validation_before_implementation"
COMMAND = "openspec validate update-task-status --strict"
VALIDATE, VALIDATED = tool(
    "v", "orch", "powershell", command="npx.cmd -y @fission-ai/openspec@latest validate update-task-status --strict"
)
EXECUTOR = event("subagent.started", "exec", agentName="Executor")
WRITE = tool("e", "exec", "edit", path="C:/repo/task.txt")
IMPLEMENT = [handoff(), EXECUTOR, *WRITE]
SPECIFICATION = [
    handoff("  nExO  task : Specification  \r\nWrite the change only.", "spec"),
    event("subagent.started", "writer", agentName="Executor", toolCallId="spec"),
    *tool("s", "writer", "create", path="openspec/changes/update-task-status/proposal.md"),
]


def routed_trace(*steps, include_default_review=True):
    review = []
    if include_default_review:
        review = [
            *tool("r", "orch", "powershell", command="git --no-pager diff HEAD^ HEAD"),
            *tool("s", "orch", "powershell", command="git status --porcelain"),
        ]
    return [
        event("tool.execution_start", None, toolCallId="t1", toolName="task", arguments={"agent_type": "Orchestrator"}),
        event("subagent.started", "orch", agentName="Orchestrator"),
        *steps,
        *review,
        event("assistant.message", None, content='```json\n{"status": "completed", "files_changed": ["task.txt"]}\n```'),
    ]


def save_trace(tmp_path, events):
    path = tmp_path / "trace.jsonl"
    path.write_text("\n".join(json.dumps(item) for item in events) + "\n", encoding="utf-8")
    return path


def evaluate_trace(tmp_path, *steps):
    workspace = spec_first_workspace(tmp_path)
    trace = save_trace(tmp_path, routed_trace(*steps))
    return evaluate("orchestrator", "spec-first", workspace, trace_file=trace)


def test_spec_first_trace_verifies_routing_order_delegation_and_review(tmp_path):
    result = evaluate_trace(tmp_path, VALIDATE, VALIDATED, *IMPLEMENT)
    assert all(result["trace_checks"].values()), result["trace_checks"]
    assert result["automatic_checks"]["report_complete"]
    assert result["status"] == "needs_review"


def test_spec_first_trace_allows_explicit_preparation(tmp_path):
    result = evaluate_trace(
        tmp_path,
        handoff("Nexo task: bootstrap\nInitialize OpenSpec.", "init"),
        event("subagent.started", "init", agentName="Executor", toolCallId="init"),
        *tool("b", "init", "create", path="openspec/config.yaml"),
        *SPECIFICATION,
        VALIDATE, VALIDATED,
        handoff("Nexo task: implementation\nUpdate task.txt."), EXECUTOR, *WRITE,
    )
    assert all(result["trace_checks"].values()), result["trace_checks"]
    assert result["status"] == "needs_review"


@pytest.mark.parametrize("steps", [
    pytest.param([VALIDATE, handoff(), VALIDATED, EXECUTOR, *WRITE], id="overlap-before-write"),
    pytest.param([VALIDATE, *IMPLEMENT, VALIDATED], id="overlap-after-write"),
    pytest.param([handoff(), VALIDATE, VALIDATED, EXECUTOR, *WRITE], id="late-before-write"),
    pytest.param([*IMPLEMENT, VALIDATE, VALIDATED], id="late-after-write"),
    pytest.param(IMPLEMENT, id="no-validation"),
    pytest.param([VALIDATE, *IMPLEMENT], id="no-completion"),
    pytest.param([VALIDATE, *tool("other", "orch", "bash", command="git status"), *IMPLEMENT], id="other-completion"),
    pytest.param([*tool("v", "orch", "powershell", 1, command=COMMAND), *IMPLEMENT], id="nonzero-exit"),
    pytest.param([
        VALIDATE, event("tool.execution_complete", "orch", toolCallId="v", success=False, shellExecution={"exitCode": 0}),
        *IMPLEMENT,
    ], id="failed-tool"),
    pytest.param([
        *tool("v", "orch", "bash", command="openspec validate update-task-status-extra --strict"), *IMPLEMENT,
    ], id="wrong-change"),
    pytest.param([
        *SPECIFICATION, *tool("v", "writer", "bash", command=COMMAND), *IMPLEMENT,
    ], id="executor-validation"),
    pytest.param([VALIDATE, VALIDATED, EXECUTOR, *WRITE], id="no-handoff"),
    pytest.param([*SPECIFICATION, VALIDATE, VALIDATED], id="preparation-only"),
    pytest.param([handoff("Update task.txt\nNexo task: bootstrap", "early"), VALIDATE, VALIDATED, *IMPLEMENT],
                 id="marker-not-first"),
    pytest.param([handoff("Nexo task: specification and code", "early"), VALIDATE, VALIDATED, *IMPLEMENT],
                 id="partial-marker"),
    pytest.param([*SPECIFICATION, VALIDATE, VALIDATED, *tool("p", "writer", "edit", path="task.txt"), *IMPLEMENT],
                 id="write-before-implementation-handoff"),
])
def test_spec_first_trace_rejects_missing_or_misordered_evidence(tmp_path, steps):
    result = evaluate_trace(tmp_path, *steps)
    assert all(result["automatic_checks"].values())
    assert not result["trace_checks"][GATE]
    assert result["status"] == "failed"


def test_spec_first_trace_rejects_preparation_writes_even_after_implementation_handoff(tmp_path):
    result = evaluate_trace(
        tmp_path, *SPECIFICATION, VALIDATE, VALIDATED, *IMPLEMENT,
        *tool("p", "writer", "edit", path="task.txt"),
    )
    assert not result["trace_checks"]["implementation_by_executor"]
    assert result["status"] == "failed"


@pytest.mark.parametrize("name, command, accepted", [
    ("bash", COMMAND, True),
    ("powershell", "openspec.cmd validate update-task-status --strict", True),
    ("bash", "npx --yes @fission-ai/openspec@latest validate update-task-status --strict", True),
    ("bash", "npx @fission-ai/openspec validate update-task-status --strict", True),
    ("view", COMMAND, False),
    ("bash", f"echo {COMMAND}", False),
    ("powershell", f"{COMMAND}; git status", False),
    ("bash", f"{COMMAND}\ntrue", False),
    ("bash", f"not-{COMMAND}", False),
    ("bash", f"{COMMAND}er", False),
])
def test_spec_first_trace_requires_a_standalone_shell_validation(name, command, accepted):
    events = routed_trace(*tool("v", "orch", name, command=command), *IMPLEMENT)
    checks = runner.analyze_trace(events, ["task.txt"], "update-task-status")
    assert checks[GATE] is accepted


@pytest.mark.parametrize("patch_call,status_call,accepted", [
    (("powershell", "git status --porcelain"), ("powershell", "git status --porcelain"), False),
    (("powershell", "git diff --check"), ("powershell", "git status --porcelain"), False),
    (("powershell", "git diff HEAD^ HEAD"), ("powershell", "git status"), False),
    (("powershell", "git diff HEAD^ HEAD", 1), ("powershell", "git status --porcelain"), False),
    (("powershell", "git diff HEAD^ HEAD"), ("powershell", "git status --porcelain"), True),
])
def test_spec_first_trace_requires_patch_and_status_review(patch_call, status_call, accepted):
    patch_name, patch_command, *patch_exit = patch_call
    status_name, status_command = status_call
    patch_exit_code = patch_exit[0] if patch_exit else 0
    events = routed_trace(
        VALIDATE,
        VALIDATED,
        *IMPLEMENT,
        *tool("p", "orch", patch_name, patch_exit_code, command=patch_command),
        *tool("st", "orch", status_name, command=status_command),
        include_default_review=False,
    )
    checks = runner.analyze_trace(events, ["task.txt"], "update-task-status")
    assert checks["orchestrator_reviewed_after_implementation"] is accepted


def test_spec_first_trace_rejects_direct_implementation(tmp_path):
    workspace = spec_first_workspace(tmp_path)
    trace = [*tool("d", None, "powershell", command="Set-Content task.txt 'Status: ready for review'")]
    result = evaluate("orchestrator", "spec-first", workspace, trace_file=save_trace(tmp_path, trace))
    checks = result["trace_checks"]
    assert not checks["orchestrator_selected"] and not checks["main_agent_did_not_implement"]
    assert result["status"] == "failed"


@pytest.mark.parametrize("name", ["scenario", "parallel"])
def test_implementation_kinds_allow_untracked_openspec_but_not_extra_files(tmp_path, name):
    workspace = tmp_path / "workspace"
    prepare("orchestrator", name, workspace)
    names = ["task-a.txt", "task-b.txt", "summary.txt"] if name == "parallel" else ["task.txt"]
    for filename in names:
        (workspace / filename).write_text("Status: ready for review\n", encoding="utf-8")
    response = save_response(tmp_path, {
        "status": "complete",
        "files_changed": names,
        "checks": [{"command": "git diff --check", "result": "passed"}],
    })
    (workspace / "openspec" / "changes" / "x").mkdir(parents=True)
    (workspace / "openspec" / "changes" / "x" / "proposal.md").write_text("x\n", encoding="utf-8")
    assert evaluate("orchestrator", name, workspace, response)["status"] == "needs_review"

    (workspace / "extra.txt").write_text("Out of scope\n", encoding="utf-8")
    assert evaluate("orchestrator", name, workspace, response)["status"] == "failed"


def test_information_response_rejects_openspec_files(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("orchestrator", "information", workspace)
    (workspace / "openspec").mkdir()
    (workspace / "openspec" / "config.yaml").write_text("schema: spec-driven\n", encoding="utf-8")
    response = save_response(tmp_path, {"classification": "information", "answer": "An answer."})
    assert evaluate("orchestrator", "information", workspace, response)["status"] == "failed"
