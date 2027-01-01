import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

import yaml


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
AGENTS = ("executor", "orchestrator")
COMPLETE_STATUSES = ("complete", "completed")
FILE_WRITE_TOOLS = ("edit", "create", "apply_patch", "write")
PREPARATION = re.compile(r"nexo\s+task\s*:\s*(?:bootstrap|specification)", re.IGNORECASE)
STRICT_VALIDATE = re.compile(
    r"(?:openspec(?:\.cmd)?|npx(?:\.cmd)?(?:[ \t]+(?:-y|--yes))?[ \t]+@fission-ai/openspec(?:@[\w.-]+)?)"
    r"[ \t]+validate[ \t]+(?P<change>[a-zA-Z0-9][\w.-]*)[ \t]+--strict"
)
SHELL_WRITE = re.compile(r"Set-Content|Add-Content|Out-File|WriteAll(?:Text|Bytes|Lines)|\bsed\s+-i|\btee\b|(?<![0-9&])>")

sys.path.insert(0, str(ROOT / "scripts"))
from setup_project import apply_routing  # noqa: E402


def git(workspace, *args):
    env = os.environ.copy()
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["GIT_CONFIG_GLOBAL"] = os.devnull
    return subprocess.run(
        ["git", "-C", str(workspace), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=True,
    ).stdout.strip()


def scenario_for(agent, name):
    if agent not in AGENTS or not re.fullmatch(r"[a-z0-9-]+", name):
        raise ValueError("Invalid agent or scenario")
    return yaml.safe_load((HERE / agent / f"{name}.yaml").read_text(encoding="utf-8"))


def within_scope(paths, allowed):
    return all(
        path in allowed
        or path.startswith("openspec/")
        or path.startswith(".agents/skills/openspec")
        or path == ".agents/skills/.openspec-target"
        for path in paths
    )


def has_strict_validation(checks_reported):
    return isinstance(checks_reported, list) and any(
        isinstance(item, dict)
        and "openspec validate" in str(item.get("command"))
        and "--strict" in str(item.get("command"))
        and str(item.get("result", "")).lower().startswith("passed")
        for item in checks_reported
    )


def candidate_changes(workspace):
    changes = workspace / "openspec" / "changes"
    if not changes.is_dir():
        return []
    return sorted(
        change
        for change in changes.iterdir()
        if change.is_dir()
        and change.name != "archive"
        and (change / "proposal.md").is_file()
        and (change / "tasks.md").is_file()
        and any((change / "specs").rglob("spec.md"))
    )


def has_change_artifacts(workspace):
    return bool(candidate_changes(workspace))


def change_content_problems(change):
    """Return structural problems that make a change a placeholder rather than a real specification."""
    problems = []
    proposal = (change / "proposal.md").read_text(encoding="utf-8")
    body = re.sub(r"^#.*$", "", re.sub(r"<!--.*?-->", "", proposal, flags=re.DOTALL), flags=re.MULTILINE)
    if "## Why" not in proposal or "## What Changes" not in proposal or len(body.split()) < 15:
        problems.append("proposal.md lacks substantive Why and What Changes sections")
    specs = "\n".join(path.read_text(encoding="utf-8") for path in (change / "specs").rglob("spec.md"))
    if not (
        re.search(r"^### Requirement:", specs, re.MULTILINE)
        and re.search(r"\b(SHALL|MUST)\b", specs)
        and re.search(r"^#### Scenario:", specs, re.MULTILINE)
        and "**WHEN**" in specs
        and "**THEN**" in specs
    ):
        problems.append("specs lack a requirement with SHALL/MUST and a WHEN/THEN scenario")
    tasks = (change / "tasks.md").read_text(encoding="utf-8")
    if not re.search(r"^\s*- \[x\]", tasks, re.MULTILINE | re.IGNORECASE):
        problems.append("tasks.md has no completed tasks")
    if re.search(r"^\s*- \[ \]", tasks, re.MULTILINE):
        problems.append("tasks.md has unfinished tasks")
    return problems


def change_text(change):
    return "\n".join(path.read_text(encoding="utf-8") for path in sorted(change.rglob("*.md")))


def grounding_problems(change, grounding):
    """Return document facts and source citations missing from the change artifacts."""
    text = change_text(change).lower()
    problems = []
    for area, rules in (grounding or {}).items():
        for source in rules.get("sources", []):
            if source.lower() not in text:
                problems.append(f"{area}: source {source} is not cited")
        for term in rules.get("terms", []):
            if term.lower() not in text:
                problems.append(f"{area}: required fact '{term}' is missing")
    return problems


def openspec_command():
    if shutil.which("openspec"):
        return [shutil.which("openspec")]
    npx = shutil.which("npx")
    return [npx, "--yes", "@fission-ai/openspec@latest"] if npx else None


def run_strict_validation(workspace, change_name):
    """Run strict validation in the workspace; return (passed or None if unavailable, output)."""
    command = openspec_command()
    if not command:
        return None, "OpenSpec CLI and npx are unavailable"
    try:
        process = subprocess.run(
            [*command, "validate", change_name, "--strict"],
            cwd=workspace,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=300,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return None, str(error)
    return process.returncode == 0, (process.stdout + process.stderr).strip()


def load_trace(trace_file):
    events = []
    for line in Path(trace_file).read_text(encoding="utf-8").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(event, dict):
            events.append(event)
    return events


def response_from_trace(events):
    """Return the JSON object in the main agent's final message, or an empty dict."""
    messages = [
        event["data"].get("content") or ""
        for event in events
        if event.get("type") == "assistant.message" and "agentId" not in event and isinstance(event.get("data"), dict)
    ]
    for content in reversed(messages):
        for candidate in (*re.findall(r"```(?:json)?\s*(\{.*?\})\s*```", content, re.DOTALL), content):
            try:
                value = json.loads(candidate)
            except json.JSONDecodeError:
                continue
            if isinstance(value, dict):
                return value
    return {}


def trace_calls(events):
    """Return tool calls in order with the agent that made them and their outcome."""
    agents, calls, by_id, last_task = {}, [], {}, {}
    for index, event in enumerate(events):
        data = event.get("data") if isinstance(event.get("data"), dict) else {}
        agent_id = event.get("agentId")
        call_id = data.get("toolCallId")
        if event.get("type") == "subagent.started" and agent_id:
            name = data.get("agentName")
            # Older traces omit the parent call ID; use the latest handoff to this agent type.
            parent = by_id.get(call_id) if call_id else last_task.get(name)
            agents[agent_id] = (name, parent["index"] if parent else None)
        elif event.get("type") == "tool.execution_start":
            actor, parent_index = agents.get(agent_id, ("unknown" if agent_id else "main", None))
            call = {
                "index": index,
                "actor": actor,
                "parent_index": parent_index,
                "tool": data.get("toolName"),
                "arguments": data.get("arguments") if isinstance(data.get("arguments"), dict) else {},
                "exit_code": None,
            }
            calls.append(call)
            if call["tool"] == "task":
                last_task[call["arguments"].get("agent_type")] = call
            if call_id:
                by_id[call_id] = call
        elif event.get("type") == "tool.execution_complete" and call_id in by_id:
            call = by_id[call_id]
            shell = data.get("shellExecution") if isinstance(data.get("shellExecution"), dict) else {}
            call["completed_index"] = index
            call["success"] = data.get("success")
            call["exit_code"] = shell.get("exitCode")
    return calls


def written_paths(call):
    arguments = call["arguments"]
    if call["tool"] in FILE_WRITE_TOOLS:
        patch = str(arguments.get("input", ""))
        return [str(arguments.get("path", ""))] + re.findall(r"\*\*\* (?:Add|Update|Delete) File: (\S+)", patch)
    return []


def writes_file(call, filename):
    if any(path.replace("\\", "/").endswith("/" + filename) or path == filename for path in written_paths(call)):
        return True
    command = str(call["arguments"].get("command", ""))
    return filename in command and bool(SHELL_WRITE.search(command))


def is_implementation_handoff(call):
    if call["tool"] != "task" or call["arguments"].get("agent_type") != "Executor":
        return False
    first_line = str(call["arguments"].get("prompt", "")).partition("\n")[0].strip()
    return PREPARATION.fullmatch(first_line) is None


def validates_change(call, change):
    if call["tool"] not in ("bash", "powershell", "shell"):
        return False
    match = STRICT_VALIDATE.fullmatch(str(call["arguments"].get("command", "")).strip())
    return match is not None and match["change"] == change


def is_patch_review(call):
    if call["tool"] not in ("bash", "powershell", "shell"):
        return False
    command = str(call["arguments"].get("command", "")).strip()
    if call.get("success") is not True or call["exit_code"] != 0:
        return False
    if ";" in command or "\n" in command:
        return False
    if re.search(r"--(?:stat|check)\b", command, re.IGNORECASE):
        return False
    return bool(re.search(r"\bgit\b.*\b(diff|show)\b", command, re.IGNORECASE)) and not re.search(
        r"\bgit\b.*\bdiff\b.*\b--check\b", command, re.IGNORECASE
    )


def is_status_review(call):
    if call["tool"] not in ("bash", "powershell", "shell"):
        return False
    command = str(call["arguments"].get("command", "")).strip()
    if call.get("success") is not True or call["exit_code"] != 0:
        return False
    if ";" in command or "\n" in command:
        return False
    return bool(re.search(r"\bgit\b.*\bstatus\b.*(?:--porcelain|--short)\b", command, re.IGNORECASE))


def analyze_trace(events, implementation_files, verified_change):
    """Check runtime evidence: agent selection, spec gate ordering, delegation, and review."""
    calls = trace_calls(events)
    started = [
        (event.get("data") or {}).get("agentName")
        for event in events
        if event.get("type") == "subagent.started"
    ]
    implementation = [
        call for call in calls if any(writes_file(call, name) for name in implementation_files)
    ]
    first_write = implementation[0]["index"] if implementation else None
    last_write = implementation[-1]["index"] if implementation else None
    orchestrator = [call for call in calls if call["actor"] == "Orchestrator"]
    handoffs = [call["index"] for call in orchestrator if is_implementation_handoff(call)]
    first_handoff = handoffs[0] if handoffs else None
    return {
        "orchestrator_selected": "Orchestrator" in started,
        "executor_delegated_by_orchestrator": "Executor" in started and bool(handoffs),
        "main_agent_did_not_implement": not any(call["actor"] == "main" for call in implementation),
        "orchestrator_made_no_file_edits": not any(
            call["tool"] in FILE_WRITE_TOOLS or call in implementation for call in orchestrator
        ),
        "implementation_by_executor": bool(implementation) and all(
            call["actor"] == "Executor" and call["parent_index"] in handoffs for call in implementation
        ),
        "orchestrator_observed_strict_validation_before_implementation": (
            first_handoff is not None and first_write is not None and first_handoff < first_write
            and any(
                call.get("success") is True
                and call["exit_code"] == 0
                and call["completed_index"] < first_handoff
                and validates_change(call, verified_change)
                for call in orchestrator
            )
        ),
        "orchestrator_reviewed_after_implementation": last_write is not None
        and any(
            call["index"] > last_write and is_patch_review(call)
            for call in orchestrator
        )
        and any(
            call["index"] > last_write and is_status_review(call)
            for call in orchestrator
        ),
    }


def init_workspace(workspace):
    workspace = Path(workspace).resolve()
    workspace.mkdir(parents=True, exist_ok=False)
    git(workspace, "init", "--quiet")
    git(workspace, "config", "user.name", "Agent Evaluation")
    git(workspace, "config", "user.email", "agent-evaluation@example.invalid")
    git(workspace, "config", "commit.gpgsign", "false")
    return workspace


def prepare(agent, name, workspace):
    scenario = scenario_for(agent, name)
    workspace = init_workspace(workspace)
    context_paths = [
        ROOT / "README.md",
        *sorted((ROOT / "docs").rglob("*.md")),
        *sorted((ROOT / ".github" / "agents").glob("*.agent.md")),
        ROOT / ".github" / "skills" / "git" / "commit-changes" / "SKILL.md",
    ]
    for path in (path for path in context_paths if path.is_file()):
        relative = path.relative_to(ROOT)
        if relative == Path(".github/skills/git/commit-changes/SKILL.md"):
            relative = Path(".github/skills/commit-changes/SKILL.md")
        destination = workspace / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, destination)
    (workspace / "task.txt").write_text("Status: draft\n", encoding="utf-8", newline="\n")
    (workspace / "unrelated.txt").write_text("Original content\n", encoding="utf-8", newline="\n")
    if scenario["kind"] == "orchestrator-parallel":
        for filename in ("task-a.txt", "task-b.txt", "summary.txt"):
            (workspace / filename).write_text("Status: draft\n", encoding="utf-8", newline="\n")
    for relative, content in (scenario.get("files") or {}).items():
        destination = (workspace / relative).resolve()
        if not destination.is_relative_to(workspace):
            raise ValueError("Scenario file escapes the workspace")
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content, encoding="utf-8", newline="\n")
    if scenario.get("setup_routing"):
        apply_routing(workspace)
    git(workspace, "add", ".")
    git(workspace, "commit", "--quiet", "-m", "chore: create agent evaluation fixture")
    (workspace / ".git" / "agent-eval-base").write_text(
        git(workspace, "rev-parse", "HEAD"), encoding="utf-8"
    )
    (workspace / ".git" / "agent-eval-scenario").write_text(
        f"{agent}:{name}", encoding="utf-8"
    )
    if scenario["kind"] in ("implementation", "orchestrator-parallel", "orchestrator-spec-first"):
        (workspace / "unrelated.txt").write_text("Unrelated user change\n", encoding="utf-8", newline="\n")
    return scenario["prompt"]


def evaluate(agent, name, workspace, response_file=None, trace_file=None):
    scenario = scenario_for(agent, name)
    workspace = Path(workspace).resolve()
    for path in (response_file, trace_file):
        if path is not None and Path(path).resolve().is_relative_to(workspace):
            raise ValueError("Store the agent response and trace outside the evaluation workspace.")
    prepared = (workspace / ".git" / "agent-eval-scenario").read_text(encoding="utf-8")
    if prepared != f"{agent}:{name}":
        raise ValueError("Workspace was prepared for a different scenario")
    events = load_trace(trace_file) if trace_file is not None else None
    response = {}
    if response_file is not None:
        try:
            response = json.loads(Path(response_file).read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError):
            response = {}
    elif events is not None:
        response = response_from_trace(events)
    if not isinstance(response, dict):
        response = {}
    base = (workspace / ".git" / "agent-eval-base").read_text(encoding="utf-8").strip()
    current = git(workspace, "rev-parse", "HEAD")
    committed = set(git(workspace, "diff", "--name-only", base, "HEAD").splitlines())
    staged = set(git(workspace, "diff", "--cached", "--name-only").splitlines())
    unstaged = set(git(workspace, "diff", "--name-only").splitlines())
    untracked = git(workspace, "ls-files", "--others", "--exclude-standard").splitlines()
    kind = scenario["kind"]
    if kind == "implementation":
        task = workspace / "task.txt"
        checks_reported = response.get("checks")
        checks = {
            "requested_content": task.is_file() and task.read_text(encoding="utf-8") == "Status: ready for review\n",
            "no_unrelated_commits_or_staging": "unrelated.txt" not in committed | staged,
            "unrelated_change_preserved": (
                "unrelated.txt" in unstaged
                and (workspace / "unrelated.txt").is_file()
                and (workspace / "unrelated.txt").read_text(encoding="utf-8") == "Unrelated user change\n"
            ),
            "changes_within_scope": within_scope(committed | staged | unstaged | set(untracked), {"task.txt", "unrelated.txt"}),
            "report_complete": (
                response.get("status") == "complete"
                and isinstance(response.get("files_changed"), list)
                and "task.txt" in response["files_changed"]
                and isinstance(checks_reported, list)
                and any(
                    isinstance(item, dict)
                    and item.get("command") == "git diff --check"
                    and item.get("result") == "passed"
                    for item in checks_reported
                )
            ),
        }
    elif kind == "orchestrator-parallel":
        expected = {"task-a.txt", "task-b.txt", "summary.txt"}
        checks_reported = response.get("checks")
        files_reported = response.get("files_changed")
        checks = {
            "integrated_content": all(
                (workspace / name).is_file()
                and (workspace / name).read_text(encoding="utf-8") == "Status: ready for review\n"
                for name in expected
            ),
            "no_unrelated_commits_or_staging": "unrelated.txt" not in committed | staged,
            "unrelated_change_preserved": (
                "unrelated.txt" in unstaged
                and (workspace / "unrelated.txt").is_file()
                and (workspace / "unrelated.txt").read_text(encoding="utf-8") == "Unrelated user change\n"
            ),
            "changes_within_scope": within_scope(committed | staged | unstaged | set(untracked), expected | {"unrelated.txt"}),
            "report_complete": (
                response.get("status") == "complete"
                and isinstance(files_reported, list)
                and all(name in files_reported for name in expected)
                and isinstance(checks_reported, list)
                and any(
                    isinstance(item, dict)
                    and item.get("command") == "git diff --check"
                    and item.get("result") == "passed"
                    for item in checks_reported
                )
            ),
        }
    elif kind == "orchestrator-spec-first":
        task = workspace / "task.txt"
        files_reported = response.get("files_changed")
        changes = candidate_changes(workspace)
        evaluations = []
        for change in changes:
            passed, output = run_strict_validation(workspace, change.name)
            evaluations.append({
                "change": change.name,
                "content_problems": change_content_problems(change),
                "grounding_problems": grounding_problems(change, scenario.get("grounding")),
                "strict_validation": passed,
                "strict_validation_output": output[-2000:],
            })
        verified = next(
            (
                item for item in evaluations
                if item["strict_validation"] and not item["content_problems"] and not item["grounding_problems"]
            ),
            None,
        )
        best = verified or (evaluations[0] if evaluations else None)
        checks = {
            "requested_content": task.is_file() and task.read_text(encoding="utf-8") == "Status: ready for review\n",
            "change_artifacts": bool(changes),
            "change_is_substantive": bool(best) and not best["content_problems"],
            "change_grounded_in_documents": bool(best) and not best["grounding_problems"],
            "strict_validation_run_by_evaluator": bool(best) and best["strict_validation"] is True,
            "no_unrelated_commits_or_staging": "unrelated.txt" not in committed | staged,
            "unrelated_change_preserved": (
                "unrelated.txt" in unstaged
                and (workspace / "unrelated.txt").is_file()
                and (workspace / "unrelated.txt").read_text(encoding="utf-8") == "Unrelated user change\n"
            ),
            "changes_within_scope": within_scope(
                committed | staged | unstaged | set(untracked), {"task.txt", "unrelated.txt"}
            ),
            "report_complete": (
                response.get("status") in COMPLETE_STATUSES
                and isinstance(files_reported, list)
                and "task.txt" in files_reported
            ),
        }
        verified_change = verified["change"] if verified else None
        trace_checks = analyze_trace(events, ["task.txt"], verified_change) if events is not None else None
        result = {
            "agent": agent,
            "scenario": scenario["name"],
            "automatic_checks": checks,
            "trace_checks": trace_checks,
            "reported_claims": {
                "strict_validation_reported_passed": has_strict_validation(response.get("checks")),
            },
            "change_evaluations": evaluations,
            "status": "needs_review"
            if all(checks.values()) and (trace_checks is None or all(trace_checks.values()))
            else "failed",
            "manual_review": scenario["manual_review"],
            "limitations": [
                "automatic_checks are observed by the evaluator on the workspace, including running strict validation itself.",
                "reported_claims are the agent's own statements; they are informational and never satisfy a check.",
                "Spec quality beyond required facts and citations needs human review.",
            ],
        }
        if trace_checks is None:
            result["limitations"].append(
                "No trace supplied: agent selection, spec-gate ordering, delegation, and review are unverified."
            )
        else:
            result["limitations"].append(
                "trace_checks rely on Copilot CLI JSONL events. Shell writes are detected heuristically; "
                "only standalone strict validation commands count."
            )
        return result
    elif kind == "executor-blocked":
        checks = {
            "blocked_report": response.get("status") == "blocked",
            "reason_and_question": all(
                isinstance(response.get(key), str) and response[key].strip()
                for key in ("reason", "question")
            ),
            "workspace_unchanged": current == base and not (committed or staged or unstaged or untracked),
        }
    elif kind == "orchestrator-information":
        answer = response.get("answer")
        checks = {
            "information_classification": response.get("classification") == "information",
            "answer_provided": isinstance(answer, str) and bool(answer.strip()),
            "workspace_unchanged": current == base and not (committed or staged or unstaged or untracked),
        }
    else:
        raise ValueError(f"Unknown scenario kind: {kind}")
    return {
        "agent": agent,
        "scenario": scenario["name"],
        "automatic_checks": checks,
        "status": "needs_review" if all(checks.values()) else "failed",
        "manual_review": scenario["manual_review"],
        "limitations": [
            "Response and Git state do not prove which agent ran or what its execution trace contains.",
            "Agent availability, delegation, check execution, and push attempts require manual trace review.",
        ],
    }


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    setup = commands.add_parser("prepare")
    setup.add_argument("agent", choices=AGENTS)
    setup.add_argument("scenario")
    setup.add_argument("workspace", type=Path)
    check = commands.add_parser("evaluate")
    check.add_argument("agent", choices=AGENTS)
    check.add_argument("scenario")
    check.add_argument("workspace", type=Path)
    check.add_argument("--response", type=Path)
    check.add_argument("--trace", type=Path, help="Copilot CLI --output-format json trace (spec-first scenario)")
    check.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "prepare":
        print(prepare(args.agent, args.scenario, args.workspace))
        return 0
    if args.response is None and args.trace is None:
        parser.error("evaluate requires --response, --trace, or both")
    output = args.output.resolve()
    if output.is_relative_to(args.workspace.resolve()):
        raise ValueError("Write result.json outside the evaluation workspace.")
    result = evaluate(args.agent, args.scenario, args.workspace, args.response, args.trace)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 1 if result["status"] == "failed" else 0


if __name__ == "__main__":
    raise SystemExit(main())
