# Skill evaluation scenarios

These are local, scenario-based evaluations, not a standardized evaluation format. They prepare disposable repositories and evaluate observed artifacts; they do not start an agent or prove a skill was loaded. Git, [uv](https://docs.astral.sh/uv/getting-started/installation/), Python 3.9+, and Node.js/npm for the push scenario are required.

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

For an actual agent evaluation, choose a scenario from the table (except `commit-changes`, which has its own instructions) and use a **new, nonexistent** disposable destination:

```powershell
uv run --with pyyaml python tests\skills\scenario_runner.py prepare branch-naming C:\temp\skill-eval-branch
```

Open the created repository in your agent, confirm the relevant skill is available and loaded, and give it the printed prompt. For `push-changes`, the fixture configures a local bare remote inside the disposable repository; do not add another remote or run the scenario in a real checkout. For the other scenarios, do not publish or push anything.

After the agent finishes, evaluate the resulting workspace. Save `result.json` outside the disposable repository:

```powershell
uv run --with pyyaml python tests\skills\scenario_runner.py evaluate branch-naming C:\temp\skill-eval-branch --output C:\temp\branch-result.json
```

Use the same scenario name for prepare and evaluate. A failed automatic check returns exit code 1. `needs_review` means the automatic checks passed but the listed manual checks remain; it is not an agent pass. Review the agent trace and evidence before drawing a conclusion. Output JSON is generated per actual run, not a checked-in result. Use fresh destinations and output paths for repeat attempts.

Each fixture copies one skill into the documented flat discovery layout. These evaluations therefore do **not** establish whether Copilot discovers the original nested `.github/skills` layout. The application is not scaffolded yet, so the two Playwright scenarios deliberately check the blocker rather than pretend to test an application.
