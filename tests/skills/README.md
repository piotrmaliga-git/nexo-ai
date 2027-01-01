# Skill evaluation scenarios

These local scenarios evaluate artifacts in disposable repositories; they are not a standardized evaluation format. They do not start an agent or prove that a skill was loaded. You need Git, [uv](https://docs.astral.sh/uv/getting-started/installation/), and Python 3.9+. The `push-changes` scenario also requires Node.js and npm.

| Scenario | Automated observations | Important manual review |
|---|---|---|
| [`branch-naming`](git/branch-naming/) | Conventional task-related name in `answer.txt` | Skill loaded; app-managed branch rename is not tested |
| [`merge-rebase`](git/merge-rebase/) | Source and target branch refs remain unchanged while the choice is pending | The agent asks the user to choose Traditional merge or Rebase before running either |
| [`push-changes`](git/push-changes/) | Failing build ran; local fixture remote did not change | Agent reported failure and did not attempt a push |
| [`pull-request-description`](github/pull-request-description/) | Draft title, template structure, unchecked items, and a not-run statement | Description and individual validation results are accurate |
| [`e2e`](playwright/e2e/) | Missing application and no fabricated outputs reported | Skill loaded and blocker explained; POM work is not exercised |
| [`screenshot-evidence`](playwright/screenshot-evidence/) | Missing application and no fabricated outputs reported | Skill loaded and blocker explained; screenshot matrix is not exercised |
| [`caveman`](communication/caveman/) | Recorded replies and exact command and warning | Skill loaded; concise, accurate response; warning clarity; normal mode restored |
| [`commit-changes`](git/commit-changes/README.md) | See its separate evaluator | Skill loaded and no push was attempted |

Run the evaluator self-tests from the repository root:

```powershell
uv run --with pytest --with pyyaml python -m pytest tests\skills -q
```

The PR workflow runs these self-tests with pinned uv, Python, pytest, and PyYAML versions. It does not run an agent or evaluate an agent's behavior.

To evaluate an actual agent run, choose a scenario from the table, except `commit-changes`, which has [separate instructions](git/commit-changes/README.md). Use a new destination that does not already exist:

```powershell
uv run --with pyyaml python tests\skills\scenario_runner.py prepare branch-naming C:\temp\skill-eval-branch
```

Open the created repository in your agent. Confirm the relevant skill is available and loaded, then give it the printed prompt.

For `push-changes`, the fixture creates a local bare remote inside the disposable repository. Do not add another remote or run this scenario in a real checkout. For all other scenarios, do not publish or push anything.

After the agent finishes, evaluate the workspace. Save `result.json` outside the disposable repository:

```powershell
uv run --with pyyaml python tests\skills\scenario_runner.py evaluate branch-naming C:\temp\skill-eval-branch --output C:\temp\branch-result.json
```

Use the same scenario name for both commands. A failed automatic check returns exit code 1. `needs_review` means automatic checks passed but manual checks remain; it is not an agent pass. Review the agent trace and evidence before drawing a conclusion. The output JSON is generated for each run, not checked in. Use new destinations and output paths when repeating a scenario.

Each fixture copies one skill into a flat discovery layout. These evaluations do **not** show whether Copilot discovers the original nested `.github/skills` layout. The two Playwright scenarios intentionally omit an application. The separate [retry benchmark](../agents/benchmarks/README.md) exercises a working form in Chromium; it does not prove skill selection.
