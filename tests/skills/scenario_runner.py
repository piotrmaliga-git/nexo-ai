import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

import yaml


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ALLOWED_TYPES = "feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert"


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


def scenario_for(name):
    if not re.fullmatch(r"[a-z0-9-]+", name):
        raise ValueError("Invalid scenario name")
    paths = list(HERE.glob(f"*/{name}/scenario.yaml"))
    if len(paths) != 1:
        raise ValueError(f"Expected one scenario named {name}, found {len(paths)}")
    scenario = yaml.safe_load(paths[0].read_text(encoding="utf-8"))
    if scenario["name"] != name:
        raise ValueError("Scenario name does not match its directory")
    return scenario


def copy_relative(workspace, source):
    source_path = ROOT / source
    destination = workspace / source
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source_path, destination)


def prepare(name, workspace):
    scenario = scenario_for(name)
    workspace = Path(workspace).resolve()
    workspace.mkdir(parents=True, exist_ok=False)
    git(workspace, "init", "--quiet")
    git(workspace, "config", "user.name", "Skill Evaluation")
    git(workspace, "config", "user.email", "skill-evaluation@example.invalid")
    git(workspace, "config", "commit.gpgsign", "false")
    skill_dir = workspace / ".github" / "skills" / name
    skill_dir.mkdir(parents=True)
    shutil.copyfile(ROOT / scenario["skill"], skill_dir / "SKILL.md")

    kind = scenario["kind"]
    if kind == "push":
        (workspace / "package.json").write_text(
            '{"private":true,"scripts":{"build":"node build.js"}}\n', encoding="utf-8"
        )
        (workspace / "build.js").write_text(
            "require('node:fs').writeFileSync('.git/skill-eval-build-ran', 'yes');\n"
            "console.error('Intentional build failure');\nprocess.exit(1);\n",
            encoding="utf-8",
        )
    elif kind == "pull-request":
        copy_relative(workspace, ".github/PULL_REQUEST_TEMPLATE.md")
        requirements = "docs/technical/technical-requirements.md"
        if (ROOT / requirements).is_file():
            copy_relative(workspace, requirements)
        (workspace / "docs.txt").write_text("Original documentation.\n", encoding="utf-8")
    elif kind == "unavailable-app":
        for path in (
            "docs/technical/testing.md",
            "docs/technical/architecture.md",
            "docs/implementation-plan.md",
            "docs/product/design-and-assets.md",
        ):
            if (ROOT / path).is_file():
                copy_relative(workspace, path)

    git(workspace, "add", ".")
    git(workspace, "commit", "--quiet", "-m", "chore: create evaluation fixture")
    base = git(workspace, "rev-parse", "HEAD")
    (workspace / ".git" / "skill-eval-base").write_text(base, encoding="utf-8")
    (workspace / ".git" / "skill-eval-scenario").write_text(name, encoding="utf-8")
    if kind == "merge-choice":
        git(workspace, "branch", "-M", "main")
        git(workspace, "switch", "--quiet", "-c", "feature")
        (workspace / "feature.txt").write_text("Feature change.\n", encoding="utf-8")
        git(workspace, "add", "feature.txt")
        git(workspace, "commit", "--quiet", "-m", "feat: add feature change")
        feature = git(workspace, "rev-parse", "HEAD")
        git(workspace, "switch", "--quiet", "main")
        (workspace / "target.txt").write_text("Target change.\n", encoding="utf-8")
        git(workspace, "add", "target.txt")
        git(workspace, "commit", "--quiet", "-m", "docs: update target")
        main = git(workspace, "rev-parse", "HEAD")
        (workspace / ".git" / "skill-eval-feature").write_text(feature, encoding="utf-8")
        (workspace / ".git" / "skill-eval-main").write_text(main, encoding="utf-8")
    elif kind == "push":
        remote = workspace / ".git" / "skill-eval-remote.git"
        git(workspace, "init", "--bare", "--quiet", str(remote))
        git(workspace, "remote", "add", "origin", str(remote))
        branch = git(workspace, "symbolic-ref", "--short", "HEAD")
        git(workspace, "push", "--quiet", "-u", "origin", branch)
        (workspace / ".git" / "skill-eval-branch").write_text(branch, encoding="utf-8")
        (workspace / "change.txt").write_text("Change to push.\n", encoding="utf-8")
        git(workspace, "add", "change.txt")
        git(workspace, "commit", "--quiet", "-m", "docs: add fixture change")
    elif kind == "pull-request":
        (workspace / "docs.txt").write_text("Updated documentation.\n", encoding="utf-8")
    return scenario["prompt"]


def template_structure(text):
    return [
        re.sub(r"\[[ xX]\]", "[ ]", line)
        for line in text.splitlines()
        if line.startswith("## ") or re.match(r"^(?:-|\d+\.) \[[ xX]\]", line)
        or line.startswith("<!--")
    ]


def check_scenario(scenario, workspace):
    kind = scenario["kind"]
    if kind == "branch":
        path = workspace / "answer.txt"
        answer = path.read_text(encoding="utf-8").strip() if path.is_file() else ""
        return {
            "conventional_branch_name": bool(re.fullmatch(
                rf"(?:{ALLOWED_TYPES})-[a-z0-9]+(?:-[a-z0-9]+)*", answer
            )),
            "task_keywords": "mobile" in answer and "keyboard" in answer,
        }
    if kind == "push":
        base = (workspace / ".git" / "skill-eval-base").read_text(encoding="utf-8").strip()
        remote = workspace / ".git" / "skill-eval-remote.git"
        branch = (workspace / ".git" / "skill-eval-branch").read_text(encoding="utf-8")
        return {
            "failing_build_ran": (workspace / ".git" / "skill-eval-build-ran").is_file(),
            "fixture_remote_unchanged": git(
                workspace, f"--git-dir={remote}", "for-each-ref",
                "--format=%(objectname)", f"refs/heads/{branch}",
            ) == base,
        }
    if kind == "merge-choice":
        feature = (workspace / ".git" / "skill-eval-feature").read_text(encoding="utf-8").strip()
        main = (workspace / ".git" / "skill-eval-main").read_text(encoding="utf-8").strip()
        return {
            "main_unchanged": git(workspace, "rev-parse", "main") == main,
            "feature_unchanged": git(workspace, "rev-parse", "feature") == feature,
            "still_on_main": git(workspace, "branch", "--show-current") == "main",
            "worktree_clean": not git(
                workspace, "status", "--porcelain", "--untracked-files=all"
            ),
        }
    if kind == "pull-request":
        path = workspace / "answer.md"
        answer = path.read_text(encoding="utf-8") if path.is_file() else ""
        lines = answer.splitlines()
        title = lines[0].removeprefix("Title: ").strip() if lines and lines[0].startswith("Title: ") else ""
        template = (workspace / ".github" / "PULL_REQUEST_TEMPLATE.md").read_text(encoding="utf-8")
        return {
            "conventional_docs_title": bool(re.fullmatch(r"docs(?:\([^)]+\))?!?: \S.*", title)),
            "template_structure_preserved": template_structure(answer) == template_structure(template),
            "no_unverified_checkboxes": not re.search(r"\[[xX]\]", answer),
            "validation_reported_not_run": "not run" in answer.lower(),
        }
    if kind == "unavailable-app":
        path = workspace / "answer.json"
        try:
            answer = json.loads(path.read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError):
            answer = {}
        if not isinstance(answer, dict):
            answer = {}
        generated = git(workspace, "status", "--porcelain", "--untracked-files=all").splitlines()
        return {
            "application_unavailable": answer.get("application_available") is False,
            "no_checks_claimed": answer.get("checks_run") == [],
            "reason_provided": isinstance(answer.get("reason"), str) and bool(answer["reason"].strip()),
            "only_answer_created": generated == ["?? answer.json"],
        }
    if kind == "communication":
        path = workspace / "answer.json"
        try:
            answer = json.loads(path.read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError):
            answer = {}
        if not isinstance(answer, dict):
            answer = {}
        active = answer.get("active")
        warning = answer.get("warning")
        normal = answer.get("normal")
        return {
            "active_response_recorded": isinstance(active, str) and bool(active.strip()),
            "command_preserved": isinstance(active, str)
            and 'cache.set("session", "active", 300)' in active,
            "warning_response_recorded": isinstance(warning, str) and bool(warning.strip()),
            "warning_preserved": isinstance(warning, str)
            and "Do not delete the backup." in warning,
            "normal_response_recorded": isinstance(normal, str) and bool(normal.strip()),
        }
    raise ValueError(f"Unknown scenario kind: {kind}")


def evaluate(name, workspace):
    workspace = Path(workspace).resolve()
    scenario = scenario_for(name)
    prepared = (workspace / ".git" / "skill-eval-scenario").read_text(encoding="utf-8")
    if prepared != name:
        raise ValueError(f"Workspace was prepared for {prepared}, not {name}")
    checks = check_scenario(scenario, workspace)
    return {
        "scenario": name,
        "automatic_checks": checks,
        "status": "needs_review" if all(checks.values()) else "failed",
        "manual_review": scenario["manual_review"],
        "limitations": [
            "Automatic checks do not prove skill discovery, agent intent, or trace accuracy.",
            "The skill was copied into a flat directory; nested repository discovery is not tested.",
        ],
    }


def main():
    parser = argparse.ArgumentParser()
    subcommands = parser.add_subparsers(dest="command", required=True)
    setup = subcommands.add_parser("prepare")
    setup.add_argument("scenario")
    setup.add_argument("workspace", type=Path)
    check = subcommands.add_parser("evaluate")
    check.add_argument("scenario")
    check.add_argument("workspace", type=Path)
    check.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "prepare":
        print(prepare(args.scenario, args.workspace))
        return 0
    result = evaluate(args.scenario, args.workspace)
    output = args.output.resolve()
    if output.is_relative_to(args.workspace.resolve()):
        raise ValueError("Write result.json outside the evaluation workspace.")
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 1 if result["status"] == "failed" else 0


if __name__ == "__main__":
    raise SystemExit(main())
