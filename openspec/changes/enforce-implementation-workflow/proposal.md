## Why

Nexo AI is meant to run a full, spec-first process for every implementation request, but today the Orchestrator can delegate coding without an OpenSpec change and the evaluators do not check for one. Users who simply say "implement X" get inconsistent process.

## What Changes

- Orchestrator classifies every request (implementation, information-only, clarification) and, for implementation, runs a mandatory flow: context intake, OpenSpec change gated by `openspec validate <change> --strict`, dependency-aware plan with parallel lanes, Executor delegation, verification.
- Executor refuses implementation handoffs that do not cite a strictly validated change (or the named bootstrap/spec task).
- Orchestrator agent description advertises implementation requests; `scripts/setup_project.py` adds a routing block to a target repository's Copilot instructions, because the plugin cannot force agent selection by the Copilot client.
- New orchestrator scenario `spec-first`, evaluated with evaluator-run strict validation, content and grounding checks, and optional Copilot CLI trace checks; existing implementation scenarios accept files under `openspec/` as in scope.
- Source and plugin agent copies stay byte-identical.

## Capabilities

### New Capabilities
- `implementation-workflow`: mandatory spec-first end-to-end workflow for implementation requests, its discoverability documentation, and its evaluation.

### Modified Capabilities

None.

## Impact

- `.github/agents/orchestrator.agent.md`, `.github/agents/executor.agent.md` and their `plugin/com.github.copilot/agents/` copies; root `README.md`.
- `tests/agents/agent_scenario_runner.py`, `tests/agents/orchestrator/` (new `spec-first.yaml`, test module, README), `tests/agents/README.md`.
- `scripts/setup_project.py`, `tests/scripts/test_setup_project.py`, the installers' final message, and `plugin/README.md`.
- No plugin version bump.
