## 1. Trace

- [x] 1.1 Add regression traces for preparation, overlapping validation and delegation, missing completion, failure and wrong change. Preserve no-trace and `needs_review` cases.
- [x] 1.2 Match validation completion to its call and evaluated change, enforce ordering at the first implementation handoff and update the agent evaluation guide.

## 2. Benchmarks

- [x] 2.1 Provide disposable business-rule, persistent API and browser retry tasks with external behavior and regression checks. Verify working and broken solutions, including broken retry.
- [x] 2.2 Document and test repeatable baseline/candidate comparisons on identical tasks, model and budget, including first-attempt success, rework, time, cost and pending reviews. Separate opt-in live runs from fast tests.

## 3. Handoffs and skills

- [x] 3.1 Update both agents for criterion-level ownership, failing/passing regression evidence, supported changed-branch coverage and integrated diff review.
- [x] 3.2 Generalize both Playwright skills, retain missing-app checks and synchronize bundled agent and skill copies.

## 4. Integration

- [x] 4.1 Review the integrated diff and evidence, including retry sensitivity and compatibility. Run `uv run --with pytest --with pyyaml python -m pytest plugin\test_plugin.py tests -q` for self-tests and bundled parity.
- [x] 4.2 Run `openspec.cmd validate verify-delivery-quality --strict` and report remaining gaps separately from verified results.
