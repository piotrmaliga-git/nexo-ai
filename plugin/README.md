# Nexo AI plugin

An [Agent Plugins 1.0](https://docs.github.com/en/copilot/concepts/customizations/plugins) package for supported Copilot clients.

## What it contains

- The **Orchestrator** and **Executor** agents (Copilot-specific).
- Eight skills: `branch-naming`, `commit-changes`, `merge-rebase`, `push-changes`, `pull-request-description`, `e2e`, `screenshot-evidence`, and `caveman`.
- MCP configuration for the read-only GitHub endpoint, plus Playwright and Chrome DevTools (both pinned to specific versions).

The installer also installs [Microsoft TokenEconomizer](https://github.com/microsoft/TokenEconomizer) as a companion plugin.

## Contents

- [Install from the marketplace](#install-from-the-marketplace)
- [Manual installation](#manual-installation)
- [Troubleshooting and removal](#troubleshooting-and-removal)
- [VS Code and the Copilot app](#vs-code-and-the-copilot-app)
- [Verify and use](#verify-and-use)
- [Requirements and limitations](#requirements-and-limitations)
- [Maintain the package](#maintain-the-package)

## Install from the marketplace

1. Clone [the Nexo AI repository](https://github.com/piotrmaliga-git/nexo-ai) using your Git client.
2. Open the cloned repository in a Copilot session that can run local commands. Paste this prompt:

```text
Initialize Nexo AI on this machine from the current repository. Inspect the local installer for my operating system in the scripts directory, explain what it will install or update, and ask for approval before running it. If I approve, run the installer, let me handle any sign-in or permission prompts, verify that the Nexo AI and TokenEconomizer plugins are installed and enabled, and report any blockers. If I decline, do not run the installer; tell me that I must install Nexo AI manually and list the tools required for a correct setup from the "Manual installation" section of plugin/README.md. Do not modify this repository or configure any target projects.
```

Copilot uses the installer in your clone: [Windows](../scripts/install.ps1) or [macOS and Linux](../scripts/install.sh). If you approve, Copilot runs it. If you decline, nothing is installed and Copilot lists the tools you need to install yourself; see [Manual installation](#manual-installation).

The installer checks for Git, Node.js 22.20.0+ with npm and npx, and Python 3.10+. It keeps compatible prerequisites. If a tool is missing or incompatible, it installs the latest stable version available from the configured package source; some Linux repositories may lag behind upstream.

If Copilot CLI is missing, the installer installs it and checks for updates. It then registers the marketplace and installs or updates and verifies both plugins. You will be prompted to sign in to Copilot; skip this if you are already signed in. The installer stops with an error if setup cannot finish.

The installer also checks for the upstream Caveman and OpenSpec CLIs. It installs either missing CLI globally with npm and leaves existing commands alone. It does not configure Caveman for your agents or run `openspec init` in your project. Your npm global bin directory must be writable by npm and available on `PATH`.

The installer sets up your machine, not your projects. To route plain implementation requests to the Orchestrator, set up each target repository once, as described in [Implementation workflow](../README.md#implementation-workflow).

Automatic prerequisite installation requires:

- **Windows:** WinGet.
- **macOS:** Homebrew.
- **Linux:** `apt-get` and `sudo`, unless you are running as root.

On other Linux distributions, install missing prerequisites with your package manager and rerun the script. The Unix installer requires `curl`; installing Copilot CLI also requires `bash`. You may need package-manager permissions and a GitHub account with Copilot access.

On macOS, the installer can reuse suitable Homebrew Node.js and Python installations even if they are not on `PATH`. It adds their paths only while the installer runs and does not change your shell configuration. To make Node.js 20+ available in new terminals for the browser MCP servers, add Homebrew's `bin` directory to your shell configuration.

TokenEconomizer runs repository hooks only after you trust its source and approve them. Browser MCP servers require a compatible browser; GitHub MCP may require separate authentication. Start a new Copilot session after installation.

## Manual installation

If you decline the installer, install and configure these yourself:

| Tool | Requirement | Manual step |
|---|---|---|
| Git | Available on `PATH`. | Install with your package manager. |
| Node.js | 22.20.0+ with `npm` and `npx` on `PATH`. | Install with your package manager. |
| Python | 3.10+ (`python` or `py` on Windows, `python3` on macOS and Linux). | Install with your package manager. |
| GitHub Copilot CLI | `copilot` on `PATH`, signed in with a Copilot-enabled account. | Install it, then run `copilot update` and `copilot login`. |
| Nexo AI marketplace | `nexo-ai-marketplace` registered from `piotrmaliga-git/nexo-ai`. | `copilot plugin marketplace add piotrmaliga-git/nexo-ai` |
| Nexo AI plugin | Installed and enabled. | `copilot plugin install nexo-ai@nexo-ai-marketplace` |
| TokenEconomizer plugin | Installed and enabled. | `copilot plugin install tokeneconomizer@nexo-ai-marketplace` |
| Caveman CLI | `caveman` on `PATH`. | `npm install --global @caveman-ai/cli@latest` |
| OpenSpec CLI | `openspec` on `PATH`. | `npm install --global @fission-ai/openspec@latest` |
| Browser (optional) | Chrome or another compatible browser for the Playwright and Chrome DevTools MCP servers. | Install a supported browser. |

Then run `copilot plugin list` to confirm both plugins are enabled, and start a new Copilot session.

## Troubleshooting and removal

- **Stale marketplace registration** (an older local `nexo-ai-marketplace` pointing to a missing checkout): run `copilot plugin marketplace remove nexo-ai-marketplace --force`, then add the GitHub marketplace again. This also uninstalls plugins from that marketplace, so continue only if removal succeeds.
- **Uninstall:** `copilot plugin uninstall nexo-ai@nexo-ai-marketplace` and `copilot plugin uninstall tokeneconomizer@nexo-ai-marketplace`, then `copilot plugin marketplace remove nexo-ai-marketplace`.

## VS Code and the Copilot app

Plugins installed by the CLI may be discovered by VS Code and the GitHub Copilot app. Check the client settings if they do not appear; client-specific settings and trust decisions are not configured by the script.

## Verify and use

In a fresh session, check that:

- the plugins `nexo-ai` and `tokeneconomizer` are enabled;
- the Orchestrator and Executor agents and the eight skills appear;
- the GitHub, Playwright, and Chrome DevTools MCP servers are available.

Installing the plugin does not guarantee its instructions are selected or followed.

The `caveman` skill is a Nexo AI response style inspired by [Caveman](https://github.com/JuliusBrussee/caveman). Ask for "caveman mode" to activate it and "normal mode" to stop. It is not the upstream runtime and does not compress tool output or route models.
The `commit-changes` skill also uses this concise style for commit messages without enabling caveman mode for the conversation.

## Requirements and limitations

| Item | Detail |
|---|---|
| Playwright MCP | Node.js 20+ and a browser. |
| Chrome DevTools MCP | Node.js LTS, npm, and Chrome. |
| GitHub MCP | Authentication is managed by the client and may be restricted by policy. No credentials are included. Review access and trust prompts. |
| Nx MCP | Not bundled. In an Nx 21.4+ workspace, add it yourself with command `npx` and args `nx mcp`. |
| Pylance | A VS Code extension, not an MCP server. Not configured by this plugin. |
| Hooks | None are bundled. |
| Evaluators | The scenario evaluators in `tests/` are a development harness. They stay in the repository and are not installed. |

Important to know before relying on the agents and skills:

- They are copied **unchanged** from this repository.
- Some need `docs/implementation-plan.md`, `docs/technical/`, or other project documents that are **not included**. Supply compatible documents in your project or adapt the instructions.
- Agent profiles do not pin a model; selection follows the Copilot client's settings. When Auto/Fusion is available and selected, the client can choose a model for the task. Availability and routing depend on the client and account.
- Project or user customizations with the same names can take precedence.

## Maintain the package

**Source of truth:** `.github/agents/`, `.github/skills/`, and `.mcp.json` at the repository root.

The repository root also contains `plugin.json` for plugin discovery by clients that expect a manifest at the repository level. It must stay identical to `plugin/plugin.json`, which is the packaged plugin manifest used by the marketplace.

When you change a source file:

1. Copy the changed agent, or the whole skill directory, into the plugin. Skills must be immediate subdirectories of `plugin/skills/`.
2. Keep the GitHub endpoint URL in `plugin/mcp.json` the same as in `.mcp.json`. Only `type` differs on purpose: `http` in the repository, `streamable-http` in the Agent Plugins schema.
3. Bump the pinned Playwright and Chrome DevTools versions deliberately, and update `plugin/test_plugin.py` to match.

When you release:

1. Update the version in the plugin manifest and in both marketplace catalogs.
2. Keep `marketplace.json` at `.github/plugin/marketplace.json` in the repository and in the packaged plugin directory.
3. Keep the TokenEconomizer entry pinned to a commit SHA in both catalogs.

Check everything from the repository root:

```powershell
uv run --with pytest --with pyyaml python -m pytest plugin\test_plugin.py tests -q
```

These checks detect drift in bundled files. They do not test runtime discovery or model behavior, so verify in a real client session. For scenario evaluation, see the [evaluator guides](../README.md#evaluating-an-agent-or-skill).
