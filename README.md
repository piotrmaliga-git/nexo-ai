![Nexo AI](assets/nexo-ai-banner.svg)

## About this tool

Nexo AI is a toolkit for AI-assisted software development in GitHub Copilot. It adds reusable agents, skills, MCP servers, and tests for implementation and review workflows.

Visit the [Nexo AI landing page](https://nexo-ai-pjm.vercel.app/) to learn more about this tool, or browse the [landing page repo](https://github.com/piotrmaliga-git/nexo-ai-landing-page) for its source code.

## Contents

- [How to install](#how-to-install)
- [MCP servers](#mcp-servers)
- [Agents approach](#agents-approach)
- [Skills](#skills)
- [Testing](#testing)
- [Plugin documentation](#plugin-documentation)

## How to install

1. Clone the [Nexo AI repository](https://github.com/piotrmaliga-git/nexo-ai).
2. Open the cloned repository in GitHub Copilot.
3. Follow the [plugin installation guide](plugin/README.md#install-from-the-marketplace).

The plugin setup installs Nexo AI on your machine. It does not change projects automatically. To use the Orchestrator for implementation requests, open each target repository in Copilot and paste:

```text
Set up this repository to route implementation requests to the Nexo AI Orchestrator. Ask me for the location of my Nexo AI clone, then run the project setup script in the scripts directory with this repository root as the target. Verify that .github/copilot-instructions.md contains the routing block and preserve existing instructions. Report missing project documentation. Do not initialize OpenSpec or commit changes.
```

For manual installation, prerequisites, troubleshooting, and removal, see [plugin/README.md](plugin/README.md).

## MCP servers

Nexo AI includes tools that give Copilot context and browser access:

| Server | Purpose |
|---|---|
| [GitHub](https://github.com/github/github-mcp-server) | Read repository, issue, pull request, and workflow context. |
| [Vercel](https://vercel.com) | Access Vercel platform context through MCP; OAuth authentication is managed by the client and subject to applicable policy controls. |
| [Netlify](https://www.netlify.com) | Access Netlify platform context through MCP; OAuth authorization-code authentication with PKCE is managed by the client and may be subject to applicable policy controls. |
| [Nx MCP](https://nx.dev/docs/reference/nx-mcp) | Nx workspace context and tools when available for the discovered workspace. |
| [Postman](https://learning.postman.com/docs/reference/postman-api/postman-mcp-server/overview/) | Postman workspace context through the US-region minimal remote MCP server; tool availability and permissions vary. |
| [Playwright](https://github.com/microsoft/playwright-mcp) | Explore web applications and support Playwright testing. |
| [Chrome DevTools](https://github.com/ChromeDevTools/chrome-devtools-mcp) | Inspect console messages, network activity, and performance. |

## Agents approach

Nexo AI uses two agents:

- **Orchestrator** — gathers context, creates an implementation plan, delegates work, and verifies the result.
- **Executor** — performs an approved, bounded implementation task and reports the changes and test results.

For implementation requests, the agents follow a spec-first workflow:

1. Read the project request and available business and technical documents.
2. Create or update an OpenSpec change and validate it.
3. Split the implementation into bounded, dependency-aware tasks. Map each acceptance criterion to an expected behavior, failure case, test, owner and pending evidence.
4. Use the Executor to implement the tasks.
5. Review the integrated diff for compatibility, duplication and unnecessary complexity. Rerun the relevant checks and reconcile each criterion with observed evidence, including before/after regression results for fixes.

See the [Orchestrator](.github/agents/orchestrator.agent.md) and [Executor](.github/agents/executor.agent.md) agent definitions for the complete workflow.

## Skills

Nexo AI provides skills for common development tasks:

- Git: [branch naming](.github/skills/git/branch-naming/SKILL.md), [commits](.github/skills/git/commit-changes/SKILL.md), [merging](.github/skills/git/merge-rebase/SKILL.md), and [pushing](.github/skills/git/push-changes/SKILL.md)
- GitHub: [pull request descriptions](.github/skills/github/pull-request-description/SKILL.md)
- Playwright: [E2E testing](.github/skills/playwright/e2e/SKILL.md) and [screenshot evidence](.github/skills/playwright/screenshot-evidence/SKILL.md)
- Communication: [Caveman mode](.github/skills/communication/caveman/SKILL.md), enabled with “caveman mode” and stopped with “normal mode”

## Testing

Requirements: Git, Python 3.9+, and [uv](https://docs.astral.sh/uv/getting-started/installation/).

Run the fast self-test suite from the repository root:

```powershell
uv run --with pytest --with pyyaml python -m pytest plugin\test_plugin.py tests -q
```

Run one test area with:

```powershell
uv run --with pytest --with pyyaml python -m pytest tests\agents -q
uv run --with pytest --with pyyaml python -m pytest tests\skills -q
```

These tests check plugin consistency and evaluator scenarios. The browser benchmark needs Playwright and Chromium and runs separately in CI. Self-tests do not start Copilot or prove that a live client selected an agent or skill.

- [Coding benchmarks](tests/agents/benchmarks/README.md) — compare instructions on a pricing fix, a persistent API and a browser retry flow using checks outside the agent workspace.
- [Agent evaluation guide](tests/agents/README.md)
- [Skill evaluation guide](tests/skills/README.md)

## Plugin documentation

The plugin package is described in [plugin/README.md](plugin/README.md).

That guide covers:

- Marketplace and manual installation
- Requirements and limitations
- VS Code and GitHub Copilot app setup
- Troubleshooting and removal
- Maintaining and releasing the plugin
