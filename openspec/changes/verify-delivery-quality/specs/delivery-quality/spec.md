## ADDED Requirements

### Requirement: Trace ordering
With a trace, `spec-first` SHALL require the Orchestrator's `openspec validate <change> --strict` for the evaluator-verified change to complete successfully before the first implementation handoff to Executor. Only explicitly scoped bootstrap and specification tasks are exempt. Existing routing, write ownership, review and independent workspace checks SHALL remain in force.

#### Scenario: Preparation before validation
- **WHEN** bootstrap or specification precedes matching validation, its successful completion precedes implementation delegation and all other checks succeed
- **THEN** the ordering check succeeds and the result is `needs_review`

#### Scenario: Premature handoff
- **WHEN** validation starts before delegation but completes after it, even before the first write
- **THEN** the result is `failed`

#### Scenario: Missing or invalid evidence
- **WHEN** the supplied trace lacks an implementation handoff or shows only incomplete, failed, late or wrong-change validation
- **THEN** the result is `failed` regardless of agent claims or later evaluator validation

#### Scenario: No trace
- **WHEN** workspace checks succeed without a trace
- **THEN** `trace_checks` is `null`, ordering remains unverified and the result is `needs_review`

### Requirement: Coding benchmarks and comparison
The toolkit SHALL provide three runnable tasks in fresh disposable repositories. Checks and results SHALL stay outside the agent workspace. Independent checks SHALL exercise requested behavior and reject regressions in each task, regardless of agent-authored tests or claims.

#### Scenario: Exercise each delivery
- **WHEN** the evaluator runs each submitted solution
- **THEN** it checks the corrected business rule and unaffected cases, API behavior and persistence across restart, and browser recovery from an initial failure by retrying plus ordinary first-attempt success

#### Scenario: Broken retry
- **WHEN** retry is deliberately broken while normal success still works
- **THEN** the browser check fails and passes again with working retry

#### Scenario: Repeatable comparison
- **WHEN** baseline and candidate runs use the same tasks, model and budget in fresh workspaces
- **THEN** the comparison reports first-attempt success before rework, rework counts, elapsed time and cost, marks unavailable measurements explicitly and never counts `needs_review` as a pass

#### Scenario: Fast self-tests
- **WHEN** the normal test suite runs
- **THEN** it checks evaluator behavior without launching live agents or paid runs, which require explicit opt-in

### Requirement: Handoff and review evidence
Orchestrator and Executor SHALL track each acceptance criterion from expected behavior through failure case, test, owner and observed evidence.

#### Scenario: Regression fix
- **WHEN** Executor reports a fix
- **THEN** it shows the regression test failing for the expected reason before the fix and passing afterward where possible, reports changed-branch coverage where supported and explains any gaps

#### Scenario: Integrated review
- **WHEN** Orchestrator reviews the combined diff
- **THEN** it checks for unnecessary abstraction, duplication and compatibility regressions, reruns relevant checks and reconciles evidence against each criterion

### Requirement: Portable Playwright skills
The E2E and screenshot-evidence skills SHALL derive application-specific locales, providers, layouts and gates from target documentation and configuration. Bundled agents and skills SHALL remain byte-identical to their sources.

#### Scenario: Different or missing application
- **WHEN** a target uses different conventions or lacks a runnable application
- **THEN** the skills follow the target's requirements or report the blocker without inventing checks or evidence
