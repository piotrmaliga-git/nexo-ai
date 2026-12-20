## 1. Lane A: agents and root README (owns .github/agents/*, plugin/com.github.copilot/agents/*, README.md)

- [x] 1.1 Update `.github/agents/orchestrator.agent.md`: description advertising implementation requests; request classification; context intake; spec gate (incl. bootstrap and docs-forbid-OpenSpec conflict); dependency-aware plan with lanes; verification and correction limits; no file edits
- [x] 1.2 Update `.github/agents/executor.agent.md`: refuse implementation handoffs lacking a strictly validated change; mark `tasks.md` items done only after checks pass; report spec defects
- [x] 1.3 Copy both agent files to `plugin/com.github.copilot/agents/` byte-identically
- [x] 1.4 Update `README.md`: mandatory flow, recommended target-repo instruction, statement that the plugin cannot force agent selection

## 2. Lane B: evaluator (owns tests/agents/**)

- [x] 2.1 Extend `tests/agents/agent_scenario_runner.py`: `orchestrator-spec-first` kind with artifact, scope, preserved-change and `openspec validate`/`--strict` reported-check assertions; accept `openspec/` as in-scope for `scenario` and `parallel` kinds
- [x] 2.2 Add `tests/agents/orchestrator/spec-first.yaml` with business/technical docs fixture and a plain implement prompt not naming OpenSpec or Orchestrator
- [x] 2.3 Update `tests/agents/orchestrator/test_orchestrator.py` to cover the new scenario and relaxed scope
- [x] 2.4 Update `tests/agents/orchestrator/README.md` and `tests/agents/README.md` (manual trace-order review; evaluators cannot prove agent selection or delegation)

- [x] 2.5 Update tests/agents/agent_scenario_runner.py and tests/agents/executor/scenario.yaml (and tests/agents/executor/README.md) so the Executor fixture includes a committed validated change cited by the handoff

## 3. Integration and verification (single owner)

- [x] 3.1 Confirm `.github/agents/*.agent.md` and plugin copies are byte-identical
- [x] 3.2 Run `uv run --with pytest --with pyyaml python -m pytest plugin\test_plugin.py tests -q` and confirm it passes
- [x] 3.3 Run `openspec validate enforce-implementation-workflow --strict` and confirm it passes
- [x] 3.4 Verify each spec scenario against the diff and report remaining gaps

## 4. Routing setup and verified evidence

- [x] 4.1 Add `scripts/setup_project.py` and its tests; point the installer and READMEs to the per-project setup step
- [x] 4.2 Require cited source documents in the specification handoff and an Orchestrator grounding review before implementation
- [x] 4.3 Make the `spec-first` fixture a routed target repository and have the evaluator run strict validation itself, reject placeholder or ungrounded changes, and treat self-reports as informational
- [x] 4.4 Add Copilot CLI trace checks for routing, spec-gate ordering, delegation, and review
- [x] 4.5 Run the live `spec-first` acceptance scenario with a plain prompt and evaluate it with its trace
