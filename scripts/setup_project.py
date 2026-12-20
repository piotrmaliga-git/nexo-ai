"""Add Nexo AI implementation routing to a target repository's Copilot instructions."""

import argparse
from pathlib import Path
import re
import sys


START = "<!-- nexo-ai:routing:start -->"
END = "<!-- nexo-ai:routing:end -->"
ROUTING_BLOCK = f"""{START}
## Nexo AI implementation workflow

When a request asks to implement, build, add, change, or fix code, a website, a service, or a feature in this repository, do not implement it yourself. Delegate the whole request, verbatim, to the `Orchestrator` custom agent, either by selecting it or by invoking it as a subagent, and relay its report. The Orchestrator reads the business and technical documents, creates an OpenSpec change and observes `openspec validate <change> --strict` pass before any code, plans the work, delegates it to `Executor`, then reviews and tests the result.

Answer information-only questions directly without editing files. If the `Orchestrator` agent is unavailable, stop and report that Nexo AI is not set up instead of implementing the request.
{END}
"""
INSTRUCTIONS = Path(".github") / "copilot-instructions.md"
DOCUMENT_DIRECTORIES = (Path("docs") / "business", Path("docs") / "technical")


def apply_routing(target):
    """Insert or replace the marked routing block; return the instructions path and whether it changed."""
    path = Path(target) / INSTRUCTIONS
    current = path.read_text(encoding="utf-8") if path.is_file() else ""
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END) + r"\n?", re.DOTALL)
    if pattern.search(current):
        updated = pattern.sub(lambda _: ROUTING_BLOCK, current, count=1)
    elif current.strip():
        updated = current.rstrip("\n") + "\n\n" + ROUTING_BLOCK
    else:
        updated = ROUTING_BLOCK
    if updated == current:
        return path, False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(updated, encoding="utf-8", newline="\n")
    return path, True


def missing_documents(target):
    return [
        directory.as_posix()
        for directory in DOCUMENT_DIRECTORIES
        if not any((Path(target) / directory).rglob("*.md"))
    ]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", nargs="?", default=".", type=Path, help="Target repository (default: current directory)")
    args = parser.parse_args(argv)
    target = args.target.resolve()
    if not target.is_dir():
        print(f"[ERROR] {target} is not a directory.", file=sys.stderr)
        return 1
    path, changed = apply_routing(target)
    print(f"{'Updated' if changed else 'Already up to date'}: {path}")
    for directory in missing_documents(target):
        print(f"[WARNING] No Markdown documents in {directory}; the Orchestrator will report the gap.")
    print("OpenSpec is initialized by the Orchestrator when the first implementation request starts.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
