# Orchestrator scenarios

- `scenario`: delegate a bounded change and validate the result.
- `information`: answer an information-only question without changing the workspace.
- `parallel`: coordinate two independent changes followed by integration; check safe delegation and progress in the trace.

- `spec-first`: a plain implementation request in a routed target repository with business and technical docs; the evaluator runs strict validation itself, rejects placeholder or ungrounded changes, and, given a Copilot CLI trace, checks routing, spec-gate ordering, delegation, and review.

Without a trace, delegation, spec-first ordering, and handoff quality require execution-trace review. See the [shared instructions](../README.md).
