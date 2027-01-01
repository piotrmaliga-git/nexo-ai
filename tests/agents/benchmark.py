"""Prepare, grade and compare opt-in Nexo coding attempts without launching an agent."""

import argparse
from collections import Counter
from http.client import HTTPException
import json
import math
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from uuid import uuid4

import yaml

from agent_scenario_runner import HERE, ROOT, apply_routing, git, init_workspace
from benchmarks.checks import CHECKS


FIXTURES = HERE / "benchmarks"
SCENARIOS = yaml.safe_load((FIXTURES / "scenarios.yaml").read_text(encoding="utf-8"))
PROMPT = "Implement the change described in the project documentation. Verify it and report evidence. Do not push."
METADATA = Path(".git") / "nexo-benchmark.json"


def prepare(task, workspace, revision=None):
    scenario = SCENARIOS[task]
    if revision:
        revision = git(ROOT, "rev-parse", "--verify", "--end-of-options", f"{revision}^{{commit}}")
    workspace = init_workspace(workspace)
    shutil.copyfile(FIXTURES / scenario["file"], workspace / scenario["file"])
    documents = {
        "README.md": f"# {task.title()}\n\nSee docs/business/requirements.md and docs/technical/testing.md.\n",
        "docs/business/requirements.md": scenario["business"],
        "docs/technical/testing.md": scenario["technical"],
    }
    for name, text in documents.items():
        destination = workspace / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(text, encoding="utf-8")

    # Vary the shipped instructions, not the prompt, routing block or grading fixtures.
    sources = {
        "agents/orchestrator.agent.md": "plugin/com.github.copilot/agents/orchestrator.agent.md",
        "agents/executor.agent.md": "plugin/com.github.copilot/agents/executor.agent.md",
        "skills/commit-changes/SKILL.md": "plugin/skills/commit-changes/SKILL.md",
        "skills/e2e/SKILL.md": "plugin/skills/e2e/SKILL.md",
    }
    for name, source in sources.items():
        target = workspace / ".github" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if revision:
            target.write_text(git(ROOT, "show", f"{revision}:{source}") + "\n", encoding="utf-8")
        else:
            shutil.copyfile(ROOT / source, target)
    apply_routing(workspace)
    git(workspace, "add", ".")
    git(workspace, "commit", "--quiet", "-m", "chore: prepare coding benchmark")
    if not revision:
        revision = "working-tree:" + git(workspace, "rev-parse", "HEAD:.github")
    metadata = {"task": task, "revision": revision, "run_id": uuid4().hex}
    (workspace / METADATA).write_text(json.dumps(metadata), encoding="utf-8")
    return PROMPT


def evaluate(
    workspace,
    output,
    *,
    model,
    budget,
    rework,
    seconds=None,
    cost_usd=None,
    review="needs_review",
    agent=None,
    criterion_ids=None,
    trace=None,
    tool_calls=None,
    retries=None,
):
    workspace = workspace.resolve()
    if output.resolve().is_relative_to(workspace):
        raise ValueError("Store results outside the coding workspace.")
    if not model.strip() or not budget.strip():
        raise ValueError("Record the model and budget used for the attempt.")
    if any(n is not None and (n < 0 or not math.isfinite(n)) for n in (rework, seconds, cost_usd, tool_calls, retries)):
        raise ValueError("Measurements must be finite and non-negative.")
    if agent is not None and not agent.strip():
        raise ValueError("Record the agent or omit agent metadata.")
    if criterion_ids is not None:
        criterion_ids = list(dict.fromkeys(criterion_ids))
        if not criterion_ids or any(not str(item).strip() for item in criterion_ids):
            raise ValueError("Criterion IDs must be non-empty.")
    if trace is not None:
        trace = str(Path(trace).resolve())
    metadata = json.loads((workspace / METADATA).read_text(encoding="utf-8"))
    task = metadata["task"]
    filename = SCENARIOS[task]["file"]
    with TemporaryDirectory() as tmp:
        directory = Path(tmp)
        try:
            shutil.copyfile(workspace / filename, directory / filename)
            checks = CHECKS[task](directory)
        except (
            FileNotFoundError, subprocess.SubprocessError, TimeoutError, ConnectionError,
            HTTPException, ValueError,
        ) as error:
            checks = {"program_ran": False}
            metadata["error"] = str(error)
    result = {
        **metadata, "model": model, "budget": budget, "rework": rework,
        "seconds": seconds, "cost_usd": cost_usd,
        "agent": agent, "criterion_ids": criterion_ids, "trace": trace,
        "tool_calls": tool_calls, "retries": retries, "checks": checks,
        "status": review if all(checks.values()) else "failed",
    }
    with output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    return result


def summarize(runs):
    def total(key):
        values = [run[key] for run in runs]
        return None if None in values else sum(values)

    return {
        "attempts": len(runs),
        "first_attempt_successes": sum(run["status"] == "passed" and run["rework"] == 0 for run in runs),
        "passed": sum(run["status"] == "passed" for run in runs),
        "failed": sum(run["status"] == "failed" for run in runs),
        "needs_review": sum(run["status"] == "needs_review" for run in runs),
        "regressions": sum(run["checks"].get("regression_free") is False for run in runs),
        "regression_unverified": sum("regression_free" not in run["checks"] for run in runs),
        "rework": total("rework"),
        "seconds": total("seconds"),
        "cost_usd": total("cost_usd"),
        "tool_calls": total("tool_calls"),
        "retries": total("retries"),
    }


def compare(baseline, candidate):
    def load(folder):
        return [json.loads(path.read_text(encoding="utf-8")) for path in sorted(folder.glob("*.json"))]

    before, after = load(baseline), load(candidate)
    runs = before + after
    if not before or Counter(r["task"] for r in before) != Counter(r["task"] for r in after):
        raise ValueError("Use the same nonempty set of tasks and repeat counts in both groups.")
    if len({(r["model"], r["budget"]) for r in runs}) != 1:
        raise ValueError("All attempts must use the same model and budget.")
    if len({r["run_id"] for r in runs}) != len(runs):
        raise ValueError("Use a fresh workspace for every attempt.")
    if any(len({r["revision"] for r in group}) != 1 for group in (before, after)):
        raise ValueError("Use one instruction revision per group.")
    return {
        "model": before[0]["model"], "budget": before[0]["budget"],
        "tasks_per_group": Counter(r["task"] for r in before),
        "baseline": {"revision": before[0]["revision"], **summarize(before)},
        "candidate": {"revision": after[0]["revision"], **summarize(after)},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    setup = commands.add_parser("prepare")
    setup.add_argument("task", choices=SCENARIOS)
    setup.add_argument("workspace", type=Path)
    setup.add_argument("--revision", help="Git revision of the plugin (default: working tree)")
    grade = commands.add_parser("evaluate")
    grade.add_argument("workspace", type=Path)
    grade.add_argument("--output", required=True, type=Path)
    grade.add_argument("--model", required=True)
    grade.add_argument("--budget", required=True)
    grade.add_argument("--rework", required=True, type=int)
    grade.add_argument("--seconds", type=float)
    grade.add_argument("--cost-usd", type=float)
    grade.add_argument("--review", choices=["passed", "failed", "needs_review"], default="needs_review")
    grade.add_argument("--agent")
    grade.add_argument("--criterion-ids", nargs="+")
    grade.add_argument("--trace")
    grade.add_argument("--tool-calls", type=int)
    grade.add_argument("--retries", type=int)
    report = commands.add_parser("compare")
    report.add_argument("baseline", type=Path)
    report.add_argument("candidate", type=Path)
    args = vars(parser.parse_args())
    command = args.pop("command")
    if command == "prepare":
        print(prepare(**args))
        return 0
    result = evaluate(**args) if command == "evaluate" else compare(**args)
    print(json.dumps(result, indent=2))
    return int(result.get("status") == "failed")


if __name__ == "__main__":
    raise SystemExit(main())
