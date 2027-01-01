## Why

The spec-first evaluator compares validation start with the first write, so it can accept implementation delegated before validation finished. Existing scenarios check artifacts and workflow, not whether delivered code works or preserves existing behavior.

## What Changes

The user-approved scope below maps each requirement and its scenarios to the toolkit sources. This toolkit has no separate business or technical documents.

| Requirement | Change | Sources |
|---|---|---|
| Trace ordering | Verify successful completion for the right change before implementation delegation. | `.github/agents/orchestrator.agent.md`, `.github/agents/executor.agent.md`, `tests/agents/README.md` |
| Coding benchmarks and comparison | Exercise three disposable coding tasks with independent checks and comparable results. | `README.md`, `tests/agents/README.md`, `tests/skills/README.md` |
| Handoff and review evidence | Connect each criterion to a failure case, test, owner and observed result. | `.github/agents/orchestrator.agent.md`, `.github/agents/executor.agent.md` |
| Portable Playwright skills | Use target-project requirements and keep bundled copies identical. | `README.md`, `tests/skills/README.md`, `openspec/config.yaml` |

## Capabilities

### New Capabilities
- `delivery-quality`: Verify implementation ordering, behavior and review evidence.

## Impact

Agent and skill sources, their plugin copies, evaluators, fixtures and usage guides. No new MCP servers, application work or live/paid runs in the fast suite.
