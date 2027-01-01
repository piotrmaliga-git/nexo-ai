# Coding benchmarks

Use one evaluator checkout for both groups. Each `prepare` creates a fresh Git repository without a remote. It copies the **plugin instructions** from the requested Git revision (default: working tree, identified by the prepared `.github` tree hash), the current routing block, project docs and one starter program. The prompt and acceptance checks stay fixed. This tests delivery, not plugin installation or agent selection.

| Task | Requested behavior | Existing behavior checked independently |
|---|---|---|
| `pricing` | Free standard shipping at exactly $50 | Prices on either side of the threshold and express fees |
| `notes` | Two notes survive an HTTP server restart in order | Empty store, creation status and payload, list response |
| `retry` | HTTP 503 preserves the draft; one retry sends the same payload and clears on 201 | Ordinary success sends once and clears the field |

## Check the graders locally

From the Nexo root, the normal pytest suite exercises the Python tasks and comparisons. To include the offline browser controls, install the matching Chromium headless shell once and run:

```powershell
uv run --with playwright==1.66.1 python -m playwright install --only-shell chromium
uv run --with pytest --with pyyaml --with playwright==1.66.1 python -m pytest tests\agents\test_benchmark.py -q
```

These controls deliberately break working solutions, including disabling retry while ordinary success still works. They do not run Copilot or measure model performance.

## Compare two revisions

1. Choose a fixed model, time or turn budget, client version and review rubric. Record the two instruction revisions. Use the same evaluator, prompt and environment each time. Run each task several times per group, alternating groups. Use a new directory and session for every attempt.
2. From the evaluator checkout, prepare the first pair. Here `HEAD` is the baseline and uncommitted plugin edits are the candidate. For reproducibility use `--revision <commit>` for both after committing.

```powershell
$root = Join-Path $env:TEMP "nexo-comparison"
New-Item -ItemType Directory -Path "$root\baseline","$root\candidate"
uv run --with pyyaml python tests\agents\benchmark.py prepare pricing "$root\before-1" --revision HEAD
uv run --with pyyaml python tests\agents\benchmark.py prepare pricing "$root\after-1"
```

3. Give the agent access only to the prepared project, not this checkout or result folders. Run the printed prompt in each project. Live attempts are manual and may cost credits. Save traces separately. Only grade reviewed code in a disposable environment: the evaluator runs submitted programs and is **not a sandbox**. It copies only the designated program to a temporary directory, not agent tests, reports or stored data. The browser intercepts requests; no external form provider is needed.
4. Review the trace, diff, tests and evidence for each criterion, including regressions, scope and compatibility. Record the actual model and budget, number of correction cycles (`0` for no rework), and measured elapsed seconds and USD cost if available. Use `--review passed` only after independent approval, `--review failed` for rejection, or omit it for `needs_review`. Automatic failures override approval and return exit code 1. Output must be a new file outside the project. Example for one reviewed attempt (replace the illustrative values):

```powershell
uv run --with pyyaml --with playwright==1.66.1 python tests\agents\benchmark.py evaluate "$root\before-1" --output "$root\baseline\pricing-1.json" --model "actual-model" --budget "10 turns" --rework 0 --seconds 75 --review passed
```

5. Repeat for the candidate, the remaining tasks and repeats. Keep one final result JSON per attempt in each group, including failures. Compare:

```powershell
uv run --with pyyaml python tests\agents\benchmark.py compare "$root\baseline" "$root\candidate"
```

The report rejects reused run IDs, unequal task counts, mixed revisions within a group, or mismatched model/budget labels. It reports counts, not a statistical significance claim. First-attempt successes require `passed` with zero rework; pending reviews never count as passes. Time and cost totals are `null` if any value is unknown. Metadata and review decisions are operator supplied; the harness cannot enforce the model or budget. For a small sample inspect individual failures before drawing conclusions.

When a trace is available, evaluate it with stable criterion IDs and optional sanitized metadata:

```powershell
python tests\agents\benchmark.py evaluate "$root\before-1" --output "$root\baseline\pricing-1.json" --model "actual-model" --budget "10 turns" --rework 0 --agent "Orchestrator+Executor" --criterion-ids P1-1 P1-2 --trace "$root\trace.jsonl" --tool-calls 18 --retries 1 --review passed
```

The output retains unknown values as `null`; it does not infer missing model, cost or tool attribution. Criterion IDs are identifiers only. Traces and logs must be sanitized for secrets and personal data before storage.
