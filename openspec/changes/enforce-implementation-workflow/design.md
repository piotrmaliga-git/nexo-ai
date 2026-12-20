## Context

The toolkit ships Orchestrator and Executor agents plus pytest scenario evaluators. The target repository is expected to hold business and technical docs; the process turns them into an OpenSpec change, a dependency-aware plan, Executor work and verified results.

## Goals / Non-Goals

**Goals:**
- Make the spec-first flow mandatory in agent instructions for implementation requests.
- Make it discoverable and evaluable as far as is technically possible.

**Non-Goals:**
- Forcing the Copilot client to select the Orchestrator (not possible from a plugin).
- Changing the plugin version or `plugin/README.md`.
- Evaluators proving agent selection or delegation order; this stays manual review.

## Decisions

- **Honest discoverability:** the plugin cannot force agent selection. A live Copilot CLI baseline confirmed that a plain prompt is implemented directly by the default agent. `scripts/setup_project.py` adds an idempotent, marked routing block to the target repository's `.github/copilot-instructions.md`; with it, the same prompt was routed to the Orchestrator. Project setup stays separate from the machine installer, and OpenSpec is bootstrapped by the Orchestrator at the first implementation request.
- **Evidence by source:** the `spec-first` evaluator runs strict validation itself and checks change content and grounding; an optional Copilot CLI trace verifies routing, ordering, delegation, and review; self-reported checks are informational only.
- **Gate on observed validation:** `openspec validate <change> --strict` must be observed passing by the Orchestrator before delegating implementation. Executor independently refuses handoffs lacking a validated change, except the explicitly named bootstrap/spec task.
- **Bootstrap with `--tools none`:** OpenSpec initialization is delegated to a bounded Executor task using `--tools none`, keeping the plugin skill tree in sync (no tool-specific skills generated).
- **Missing docs do not waive gates:** gaps are reported; work continues from the request and repository conventions. Docs that forbid OpenSpec trigger a question to the user.
- **Evaluator scope:** a new `spec-first` scenario (kind `orchestrator-spec-first`) checks artifacts and a reported strict-validate check automatically; trace order is manual. Existing `scenario` and `parallel` kinds allow `openspec/` paths as in-scope but still reject other unrelated files; the information scenario still requires an unchanged workspace.
- **Executor fixture cites a validated change:** because Executor now refuses handoffs without a validated change, the Executor `scenario` fixture commits an OpenSpec change and its handoff cites it; `missing-handoff` stays blocked.
- **Lanes:** Lane A (agents, plugin copies, README) and Lane B (evaluator files) are independent with exclusive file ownership; integration verifies byte-identical agent copies and the full suite.
- **`plugin/README.md` untouched** because it holds unrelated uncommitted user edits.

## Risks / Trade-offs

- Instruction-only enforcement depends on model compliance → mitigated by Executor-side refusal and manual trace review.
- Allowing `openspec/` in existing scenarios slightly widens accepted edits → limited to that directory.
