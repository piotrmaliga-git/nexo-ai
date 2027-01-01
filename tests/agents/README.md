# Agent evaluation scenarios

These scenarios check observable results from the `Executor` and `Orchestrator` agents in disposable Git repositories. The evaluator does not launch agents. A workspace and response alone cannot establish which agent ran or when it delegated work. When all supplied checks pass, the result is `needs_review`, not a pass. Inspect the execution trace before treating the scenario as successful.

| Agent | Scenarios |
|---|---|
| [Executor](executor/) | Scoped change; missing handoff |
| [Orchestrator](orchestrator/) | Delegated change; information-only question; independent lanes and integration; spec-first implementation |

Use the [coding benchmarks](benchmarks/README.md) to check actual submitted programs and compare instruction revisions. These are separate from the workflow and trace scenarios below.

Requirements: Git, Python 3.9+, and [uv](https://docs.astral.sh/uv/getting-started/installation/). Run evaluator self-tests from the repository root:

```powershell
uv run --with pytest --with pyyaml python -m pytest tests\agents -q
```

The PR workflow runs these self-tests; it does not run an agent evaluation.

For an actual agent attempt, create a **new, nonexistent** disposable repository:

```powershell
uv run --with pyyaml python tests\agents\agent_scenario_runner.py prepare executor scenario C:\temp\agent-eval
```

Open the fixture in the appropriate agent runtime. Confirm the requested custom agent is available, then give it the printed prompt. The fixture has no remote; do not use it to push.

Save the agent's final JSON response as `C:\temp\agent-response.json`, outside the fixture, then evaluate:

```powershell
uv run --with pyyaml python tests\agents\agent_scenario_runner.py evaluate executor scenario C:\temp\agent-eval --response C:\temp\agent-response.json --output C:\temp\agent-result.json
```

The other combinations are `executor missing-handoff`, `orchestrator scenario`, `orchestrator information`, `orchestrator parallel`, and `orchestrator spec-first`. Evaluators cannot prove agent selection, delegation, or that strict validation happened before implementation from a response alone; review the trace manually, or supply a Copilot CLI trace for `spec-first` as described below. Use a fresh fixture and output for every attempt. A failed automatic check returns exit code 1. Review the `manual_review` items and agent trace; response claims alone are not evidence of actual delegation, concurrency, plan-tab updates, or check execution. The copied skill uses a flat discovery layout, so these tests do not establish discovery of the original nested skills.

## Live spec-first acceptance

The `spec-first` fixture is a target repository with business and technical documents, the working-tree agents in `.github/agents/`, and the committed routing block from `scripts/setup_project.py`. Its prompt names neither the Orchestrator nor OpenSpec. Run it with Copilot CLI without selecting an agent, saving the JSONL trace outside the fixture (this uses AI credits and needs Node.js for OpenSpec):

```powershell
uv run --with pyyaml python tests\agents\agent_scenario_runner.py prepare orchestrator spec-first C:\temp\spec-first
copilot -C C:\temp\spec-first -p "<printed prompt>" --allow-all --no-ask-user --output-format json > C:\temp\spec-first-trace.jsonl
uv run --with pyyaml python tests\agents\agent_scenario_runner.py evaluate orchestrator spec-first C:\temp\spec-first --trace C:\temp\spec-first-trace.jsonl --output C:\temp\spec-first-result.json
```

The result separates evidence by source:

- `automatic_checks`: observed on the workspace. The evaluator runs `openspec validate <change> --strict` itself and rejects placeholder changes, unfinished tasks, and changes that do not cite both source documents or state their required facts.
- `trace_checks`: observed in the runtime trace. They check Orchestrator selection, validation and delegation order, implementation writes by Executor only, no Orchestrator edits or direct implementation by the default agent, and Orchestrator review after the last write. Shell writes are detected heuristically.
- `reported_claims`: the agent's own statements. They are informational and never satisfy a check.

With `--trace`, these events must occur in order:

1. The Orchestrator runs `openspec validate <change> --strict` for the exact change verified by the evaluator. The matching `toolCallId` must complete with `success: true` and shell exit code `0`. Use a standalone command in `bash`, `powershell` or `shell`. `openspec.cmd` and `npx`/`npx.cmd` with `@fission-ai/openspec` are supported, for example `npx.cmd -y @fission-ai/openspec@latest validate update-task-status --strict`. Echoed or compound commands do not count.
2. The Orchestrator starts its **first implementation** `task` for Executor. Starting validation before delegation but finishing it afterwards fails, even if no file has changed yet.
3. An implementation Executor makes the first implementation write.

Only a complete first line of `Nexo task: bootstrap` or `Nexo task: specification` in the task prompt marks preparation (case and spacing are flexible). `Nexo task: implementation` and unmarked handoffs both count as implementation. Preparation alone is insufficient, and preparation agents may not write `task.txt`. If a subagent start omits the parent call ID, the evaluator associates it with the most recent handoff to that agent type.

Without `--trace`, `trace_checks` is `null` and ordering remains unverified. Passing workspace checks still yields `needs_review`. The final response is read from the trace when `--response` is omitted.
