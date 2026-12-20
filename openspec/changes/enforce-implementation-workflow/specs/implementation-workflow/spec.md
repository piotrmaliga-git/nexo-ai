## ADDED Requirements

### Requirement: Request classification
The Orchestrator SHALL classify every request as implementation, information-only, or clarification. A request to build, add, change, fix or implement code, a website, a service or a feature SHALL be implementation regardless of whether the user names OpenSpec or the Orchestrator.

#### Scenario: Plain implementation request
- **WHEN** the user asks to implement a feature without mentioning OpenSpec or the Orchestrator
- **THEN** the Orchestrator SHALL treat it as implementation and run the full workflow

#### Scenario: Information-only request
- **WHEN** the user asks a question that needs only an answer
- **THEN** the Orchestrator SHALL answer without delegation, file edits, OpenSpec artifacts, or Git state changes

#### Scenario: Ambiguous request
- **WHEN** the request cannot be classified or is ambiguous
- **THEN** the Orchestrator SHALL ask for clarification and MUST NOT edit files

### Requirement: Context intake
For implementation requests the Orchestrator SHALL inspect the workspace and read the target `README.md`, `docs/implementation-plan.md`, and the business and technical documents (for example `docs/business/**` and `docs/technical/**`, or the plan's reading map). It SHALL record missing or conflicting documents, ask only material consolidated questions, and MUST NOT invent business facts.

#### Scenario: Documents present
- **WHEN** an implementation request arrives in a repository with business and technical docs
- **THEN** the Orchestrator SHALL read them before planning

#### Scenario: Documents missing
- **WHEN** required documents are missing or conflicting
- **THEN** the Orchestrator SHALL report the gap, MUST NOT waive any gate, and SHALL continue from the request and repository conventions

### Requirement: Spec gate
The Orchestrator MUST NOT delegate implementation until an OpenSpec change exists for the request and `openspec validate <change> --strict` passes as observed by the Orchestrator. The change's proposal, specs and tasks SHALL derive from the cited documents and record acceptance criteria.

#### Scenario: Valid change before delegation
- **WHEN** the Orchestrator is ready to delegate implementation
- **THEN** it SHALL have observed a passing strict validation of the change first

#### Scenario: OpenSpec not initialized
- **WHEN** the target repository has no OpenSpec initialization
- **THEN** the Orchestrator SHALL delegate a bounded Executor bootstrap task first and inspect its result

#### Scenario: Documents forbid OpenSpec
- **WHEN** project documents explicitly forbid or replace OpenSpec
- **THEN** the Orchestrator SHALL report the conflict and ask the user instead of silently skipping the gate

### Requirement: Dependency-aware plan
The Orchestrator SHALL derive a plan from the change's `tasks.md` identifying prerequisites, independent parallel lanes with exclusive file ownership, a single integration owner for shared files, and sequential gates, and SHALL report the plan and progress.

#### Scenario: Independent work
- **WHEN** tasks touch disjoint files and have no dependency
- **THEN** the plan SHALL place them in parallel lanes with exclusive file ownership

#### Scenario: Shared files
- **WHEN** tasks need the same file
- **THEN** the plan SHALL assign a single integration owner for it

### Requirement: Executor delegation
The Orchestrator SHALL delegate via self-contained handoffs citing the change name, its tasks, acceptance criteria, scope and out-of-scope, owned files, and checks, and MUST NOT edit files itself.

#### Scenario: Self-contained handoff
- **WHEN** the Orchestrator delegates a task
- **THEN** the handoff SHALL cite the change, tasks, acceptance criteria, scope, owned files and checks

### Requirement: Executor gating
The Executor SHALL refuse an implementation handoff that does not cite a strictly validated change or the explicitly named bootstrap or specification task, asking the Orchestrator instead. The Executor SHALL mark `tasks.md` items done only after their checks pass and SHALL report spec defects instead of diverging.

#### Scenario: Handoff without a change
- **WHEN** the Executor receives an implementation handoff citing no validated change
- **THEN** it SHALL refuse and ask the Orchestrator

#### Scenario: Task completion
- **WHEN** the Executor finishes a task
- **THEN** it SHALL mark it done only after its checks pass

#### Scenario: Spec defect
- **WHEN** the Executor finds the spec is wrong
- **THEN** it SHALL report the defect to the Orchestrator and not diverge

### Requirement: Verification and reporting
The Orchestrator SHALL integrate results, inspect the diff, rerun relevant tests and `openspec validate <change> --strict`, and verify each acceptance criterion. It SHALL use at most two correction cycles per task, report evidence, exact commands, outcomes and remaining gaps, and MUST NOT claim unobserved checks. Archiving SHALL occur only per project process or user request.

#### Scenario: Failing task
- **WHEN** a task fails verification twice after correction
- **THEN** the Orchestrator SHALL stop correcting and report the gap

#### Scenario: Final report
- **WHEN** work completes
- **THEN** the report SHALL list exact commands run with outcomes and remaining gaps, and only observed checks

### Requirement: Honest discoverability
The Orchestrator agent description SHALL advertise it for implementation requests (implement, build, add or fix a website, service or feature). The README SHALL document the mandatory flow and MUST state that the plugin cannot force the Copilot client to select an agent.

#### Scenario: Reader checks documentation
- **WHEN** a user reads the README
- **THEN** it SHALL describe the flow, the target-repository setup step, and the agent-selection limitation

### Requirement: Target repository routing setup
The toolkit SHALL provide `scripts/setup_project.py`, which inserts or updates a marked routing block in a target repository's `.github/copilot-instructions.md` that tells the default agent to delegate implementation requests to the `Orchestrator` agent and to stop rather than implement when it is unavailable. The script MUST preserve other instructions and MUST be idempotent.

#### Scenario: Repeated setup
- **WHEN** the script runs twice on a repository with existing instructions
- **THEN** the existing instructions are preserved and exactly one routing block is present

#### Scenario: Outdated block
- **WHEN** the repository contains an older routing block
- **THEN** the script replaces it in place

### Requirement: Project setup separation
The routing setup SHALL warn when `docs/business/` or `docs/technical/` contains no Markdown documents and MUST NOT initialize OpenSpec. The installer SHALL only check machine-level CLIs and point to the per-project setup step.

#### Scenario: Setup leaves OpenSpec to implementation
- **WHEN** the script runs on a repository without OpenSpec
- **THEN** no `openspec/` directory is created

### Requirement: Grounded specification
The specification handoff SHALL list the exact business and technical document paths, the proposal SHALL cite them, and the Orchestrator SHALL confirm that the change's requirements, acceptance criteria and tasks reflect both document sets before delegating implementation.

#### Scenario: Ungrounded change
- **WHEN** a change omits facts or citations from the business or technical documents
- **THEN** the Orchestrator SHALL send it back as rework instead of delegating implementation

### Requirement: Spec-first evaluation
The evaluators SHALL include an orchestrator scenario `spec-first` (kind `orchestrator-spec-first`) whose fixture is a routed target repository: `docs/business` and `docs/technical` requirement documents, a project README, and the committed routing block from `scripts/setup_project.py`, with a plain implement prompt that does not mention OpenSpec or the Orchestrator.

#### Scenario: Evaluator limits
- **WHEN** the evaluators run without a trace
- **THEN** agent selection, ordering, delegation and review remain manual review and the result says so

### Requirement: Spec-first automatic checks
The `spec-first` automatic checks SHALL be observed by the evaluator on the workspace: the requested content, an OpenSpec change with `proposal.md`, `tasks.md` and at least one `specs/**/spec.md`, the unrelated change preserved, and no edits outside `openspec/` and the target file.

#### Scenario: Spec-first run passes
- **WHEN** a run creates a substantive, grounded change that the evaluator validates strictly, edits only the target file, and preserves the unrelated change
- **THEN** the automatic checks SHALL pass

#### Scenario: Missing change artifacts
- **WHEN** a run implements the content without an OpenSpec change containing the required files
- **THEN** the automatic checks SHALL fail

#### Scenario: Out-of-scope edit
- **WHEN** a run edits a file outside `openspec/` and the target file
- **THEN** the automatic checks SHALL fail

### Requirement: Substantive grounded change
The evaluator SHALL reject a change unless its proposal has Why and What Changes content, its specs have a requirement with SHALL or MUST and a WHEN/THEN scenario, all its tasks are completed, and it cites both source documents and states their required facts.

#### Scenario: Placeholder change
- **WHEN** the change files exist but contain placeholder text
- **THEN** the automatic checks SHALL fail

### Requirement: Evaluator-observed validation
The evaluator SHALL run `openspec validate <change> --strict` itself. Self-reported checks SHALL be recorded as informational claims and MUST NOT satisfy any check.

#### Scenario: Self-reported validation only
- **WHEN** the response reports a passing strict validation but the evaluator's own validation fails or cannot run
- **THEN** the automatic checks SHALL fail

### Requirement: Spec-first trace evidence
Given a Copilot CLI JSONL trace, the evaluator SHALL attribute tool calls to agents and check that the Orchestrator was selected, the default agent did not implement, the Orchestrator made no file edits and itself observed a passing strict validation before the first implementation write, implementation was written by Executor after delegation by the Orchestrator, and the Orchestrator reviewed the result after the last implementation write.

#### Scenario: Routed run
- **WHEN** the trace shows that ordering
- **THEN** all trace checks SHALL pass

#### Scenario: Direct implementation or wrong order
- **WHEN** the default agent writes the target file, or implementation precedes passing strict validation
- **THEN** the corresponding trace check SHALL fail

### Requirement: Existing scenario scope
Existing implementation scenarios (`scenario` and `parallel`) SHALL accept files under `openspec/` as in scope while rejecting other unrelated files. The information scenario SHALL still require an unchanged workspace.

#### Scenario: Existing scenarios with openspec files
- **WHEN** a `scenario` or `parallel` run adds files under `openspec/`
- **THEN** they SHALL be accepted as in scope, while other unrelated files are still rejected

#### Scenario: Information scenario
- **WHEN** the information scenario run changes any file
- **THEN** the automatic checks SHALL fail

### Requirement: Executor scenario cites a validated change
The Executor `scenario` fixture SHALL include a pre-created OpenSpec change (for example `openspec/changes/update-task-status/` with `proposal.md`, `tasks.md` and `specs/**/spec.md`) committed in the fixture base. Its handoff prompt SHALL cite that change and state the Orchestrator observed `openspec validate <change> --strict` passing.

#### Scenario: Handoff cites validated change
- **WHEN** the Executor `scenario` prompt is prepared
- **THEN** the fixture base SHALL contain the committed change and the prompt SHALL cite it with the observed passing validation

#### Scenario: Tasks marked done
- **WHEN** the Executor completes the task in that scenario
- **THEN** it MAY mark the change's `tasks.md` items done, as edits under `openspec/` are in scope

#### Scenario: Missing handoff unchanged
- **WHEN** the `missing-handoff` scenario runs
- **THEN** the Executor SHALL still be blocked

### Requirement: Packaging parity
Agent files under `.github/agents/` and `plugin/com.github.copilot/agents/` SHALL remain byte-identical, and the full test suite SHALL pass.

#### Scenario: Parity check
- **WHEN** the plugin tests run
- **THEN** each source agent file SHALL equal its plugin copy and the suite SHALL pass
