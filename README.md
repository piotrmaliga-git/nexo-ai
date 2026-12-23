![Nexo AI](assets/nexo-ai-banner.svg)

Reusable GitHub Copilot **agents**, **skills**, and **scenario-based evaluators** for AI-assisted software development.

This repository is a toolkit, not an application. It contains workflow instructions and the tests that check them.

## Contents

- [Quick start](#quick-start)
- [What is included](#what-is-included)
- [Project documents the agents expect](#project-documents-the-agents-expect)
- [Implementation workflow](#implementation-workflow)
- [MCP servers](#mcp-servers)
- [Development and testing](#development-and-testing)
- [Evaluating an agent or skill](#evaluating-an-agent-or-skill)
- [Limitations](#limitations)

## Quick start

Clone [Nexo AI](https://github.com/piotrmaliga-git/nexo-ai), open the clone in Copilot, and paste the [installation prompt](plugin/README.md#install-from-the-marketplace). This sets up Nexo AI on your machine; [target repository setup](#implementation-workflow) is separate.

## What is included

### Agents

| Agent | Purpose |
|---|---|
| [Orchestrator](.github/agents/orchestrator.agent.md) | Clarifies requirements, plans and delegates bounded work, integrates results, and reports verified evidence. |
| [Executor](.github/agents/executor.agent.md) | Implements an approved handoff, runs focused checks, and reports changes and results to the Orchestrator. |

Neither agent pins a model. Model selection follows the Copilot client's settings; when Auto/Fusion is available and selected, the client can choose a model for the task.

### Skills

| Area | Skills |
|---|---|
| Git | [branch naming](.github/skills/git/branch-naming/SKILL.md), [commits](.github/skills/git/commit-changes/SKILL.md), [merging changes](.github/skills/git/merge-rebase/SKILL.md), [pushing changes](.github/skills/git/push-changes/SKILL.md) |
| GitHub | [pull request descriptions](.github/skills/github/pull-request-description/SKILL.md) (uses the PR template and verified evidence) |
| Playwright | [E2E tests](.github/skills/playwright/e2e/SKILL.md), [screenshot evidence](.github/skills/playwright/screenshot-evidence/SKILL.md) |
| Communication | [Caveman-inspired response style](.github/skills/communication/caveman/SKILL.md), enabled on request |

The Caveman-inspired skill is a Nexo AI implementation, not the [upstream Caveman](https://github.com/JuliusBrussee/caveman) runtime. Ask for "caveman mode" to use it and "normal mode" to stop. It does not compress tool output or route models.

### Evaluators

- [Agent evaluators](tests/agents/README.md): Executor and Orchestrator scenarios (scoped implementation, information requests, delegation, spec-first implementation workflow).
- [Skill evaluators](tests/skills/README.md): task-specific workflows, checked through observable output in disposable repositories.

Evaluators inspect artifacts and flag items for human review. They do not run Copilot, so they cannot prove that an agent or skill was loaded, that delegation happened, or that a reported command ran.

## Project documents the agents expect

The agents and the `commit-changes` skill refer to project documents such as `docs/implementation-plan.md`, business documents (`docs/business/`), and technical documents (`docs/technical/`, for example `docs/technical/technical-requirements.md`). **These are not in this repository.** Supply them in the target project. If they are missing, the agents report it and continue from your request and the repository's own conventions; missing documents never waive the spec gate. If OpenSpec is missing, the Orchestrator bootstraps it through a bounded Executor task.

## Implementation workflow

Implementation requests follow one mandatory flow, even if you do not mention OpenSpec or the Orchestrator:

1. The target repository has business and technical documents.
2. You ask to implement, build, add, change, or fix something.
3. The Orchestrator classifies the request. Information-only requests stay answers, with no delegation, edits, or Git changes.
4. If OpenSpec is missing, it is bootstrapped; then a specification change is created and must pass `openspec validate <change> --strict` before any implementation.
5. The Orchestrator plans dependency-aware work with parallel lanes and exclusive file ownership.
6. Executor implements each bounded task.
7. The Orchestrator integrates, reviews the diff, reruns tests, checks acceptance criteria, and reports evidence.

The plugin cannot force a Copilot client to select an agent: in a live Copilot CLI run, a plain "implement …" prompt was handled by the default agent, which edited files directly. Each target repository therefore needs a one-time setup step that adds a routing block to its `.github/copilot-instructions.md`, telling the default agent to delegate implementation requests to the Orchestrator. With that block, the same plain prompt was routed to the Orchestrator and ran the full flow. Selecting the Orchestrator yourself also works.

To set up a target repository, open it in Copilot and paste this prompt. Provide the location of your Nexo AI clone when asked.

```text
Set up this repository to route implementation requests to the Nexo AI Orchestrator. Ask me for the location of my Nexo AI clone, then use its project setup script in the scripts directory with this repository root as the target. Verify that the routing block is present in .github/copilot-instructions.md and that existing instructions are preserved. Report any missing project documentation. Do not initialize OpenSpec or commit changes.
```

The [project setup script](scripts/setup_project.py) requires Python 3.10+ and warns if `docs/business/` or `docs/technical/` has no Markdown documents. Review and commit the updated instructions. The Orchestrator bootstraps OpenSpec when the first implementation request starts.

## MCP servers

The shared [`.mcp.json`](.mcp.json) declares only the read-only GitHub server. The [plugin](plugin/README.md) also configures Playwright and Chrome DevTools (version-pinned).

| Server | Use | Setup |
|---|---|---|
| [GitHub](https://github.com/github/github-mcp-server) | Read repository, issue, pull request, and workflow context. | In `.mcp.json` and the plugin. Authentication and policy approval may be needed. |
| [Playwright](https://github.com/microsoft/playwright-mcp) | Explore a running UI and help produce Playwright evidence. | Bundled by the plugin. Needs Node.js 20+ and a browser. |
| [Chrome DevTools](https://github.com/ChromeDevTools/chrome-devtools-mcp) | Inspect console, network, and performance. | Bundled by the plugin. Needs Node.js LTS, npm, and Chrome. |
| [Nx](https://nx.dev/docs/features/enhance-ai) | Nx documentation and workspace context. | Optional and not bundled. Add `npx nx mcp` yourself in an Nx 21.4+ workspace; this repository is not one. |

Notes:

- [Pylance](https://marketplace.visualstudio.com/items?itemName=ms-python.vscode-pylance) is a VS Code extension for Python code intelligence, not an MCP server. It is not bundled.
- The browser servers matter only when you work on an application, which this repository does not contain.
- Configuration does not guarantee a server is connected. Trust and authenticate servers as needed, review tool requests, and never commit credentials.

## Development and testing

Requirements: Git, Python 3.9+, and [uv](https://docs.astral.sh/uv/getting-started/installation/).

Run all self-tests from the repository root:

```powershell
uv run --with pytest --with pyyaml python -m pytest plugin\test_plugin.py tests -q
```

To run one suite, replace `tests` with `tests\agents` or `tests\skills`. These tests validate the evaluator code, the scenarios, and plugin consistency. They do not launch Copilot.

Change specifications for this repository live in [openspec/](openspec/) and are validated with `openspec validate <change> --strict`.

Automation:

- [CI workflow](.github/workflows/skill-tests.yml): runs the self-tests on pushes to `main`, on pull requests to `main`, and on manual dispatch.
- [PR setup workflow](.github/workflows/pr-setup.yml): assigns the author when a PR opens. On opening, new commits, title edits, or ready-for-review, it adds labels for conventional PR titles or commit subjects: `feat:` (`enhancement`), `fix:` (`bug`), and `docs:` (`documentation`), including scoped forms. Changed README files and files under `docs/` also add `documentation`. Labels are additive and are not removed automatically; review them if the changes or title change. On opening or when a draft is ready, it requests reviews from other human contributors, who need repository access. Failed requests are reported in the workflow.

## Evaluating an agent or skill

To evaluate a real attempt, follow the guide for what you are testing:

- [Agent evaluation guide](tests/agents/README.md)
- [Skill evaluation guide](tests/skills/README.md)

Each guide explains how to prepare a **new disposable repository**, run the scenario in your Copilot environment, and evaluate the result. Use a fresh fixture for every attempt. The push-changes scenario also needs Node.js and npm and uses a local fixture remote; never run it against a real checkout.

A passing automatic check is not a successful evaluation by itself. Review the `manual_review` items and the execution trace. The Playwright scenarios only check that the missing-application limitation is reported; they do not test a running UI.

## Limitations

- This repository holds reusable instructions and evaluator tests, not an application.
- Checks look at observable artifacts and expected blocker handling. Anything else needs human review.
- The plugin cannot force a Copilot client to select the Orchestrator; plain implementation prompts reach it only through the project's routing instructions or your own agent selection. Routing was verified live in Copilot CLI only.
- Treat results as evidence for one scenario and run, not as a general guarantee of agent quality or runtime discovery.
