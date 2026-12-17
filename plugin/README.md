# Nexo AI plugin

An [Agent Plugins 1.0](https://docs.github.com/en/copilot/concepts/customizations/plugins) package for supported Copilot clients.

## What it contains

- The **Orchestrator** and **Executor** agents (Copilot-specific).
- Eight skills: `branch-naming`, `commit-changes`, `merge-rebase`, `push-changes`, `pull-request-description`, `e2e`, `screenshot-evidence`, and `caveman`.
- MCP configuration for the read-only GitHub endpoint, plus Playwright and Chrome DevTools (both pinned to specific versions).

The marketplace also lists [Microsoft TokenEconomizer](https://github.com/microsoft/TokenEconomizer) as a companion plugin; install it in step 4 of the [installation guide](#install-from-the-marketplace).

## Contents

- [Install from the marketplace](#install-from-the-marketplace)
- [Troubleshooting and removal](#troubleshooting-and-removal)
- [VS Code and the Copilot app](#vs-code-and-the-copilot-app)
- [Verify and use](#verify-and-use)
- [Requirements and limitations](#requirements-and-limitations)
- [Maintain the package](#maintain-the-package)

## Install from the marketplace

You need [Git](https://git-scm.com/install/) and a GitHub account with Copilot access. No local Nexo AI checkout is needed.

### 1. Install Copilot CLI

Skip this step if `copilot --version` already works.

**Windows** (PowerShell; open a new window afterwards):

```powershell
winget install GitHub.Copilot
```

**Linux** (needs `curl` and `bash`):

```bash
curl -fsSL https://gh.io/copilot-install | bash
```

**macOS** (needs [Homebrew](https://brew.sh/)):

```bash
brew install --cask copilot-cli
```

If `copilot` is not found afterwards, see the [official installation guide](https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/install-copilot-cli).

### 2. Sign in

Run `copilot`, enter `/login`, and follow the prompts. Enter `/exit` to return to your terminal. Skip this if you are already signed in.

### 3. Install the plugin

Run these commands one at a time (PowerShell on Windows, a terminal on Linux or macOS). You can run them from any project.

```bash
copilot plugin marketplace add piotrmaliga-git/nexo-ai
copilot plugin install nexo-ai@nexo-ai-marketplace
```

### 4. Install TokenEconomizer

TokenEconomizer is a companion plugin. Install it with:

```bash
copilot plugin install tokeneconomizer@nexo-ai-marketplace
```

TokenEconomizer needs Python 3.10+ and runs repository hooks once you trust its source and approve them. Read its [installation guide](https://github.com/microsoft/TokenEconomizer/blob/main/plugin/README.md) first.

### 5. Verify the installation

```bash
copilot plugin list
```

Confirm that both `nexo-ai` and `tokeneconomizer` are listed. Then start a new Copilot session and use `/env` to see the loaded components.

## Troubleshooting and removal

- **Stale marketplace registration** (an older local `nexo-ai-marketplace` pointing to a missing checkout): run `copilot plugin marketplace remove nexo-ai-marketplace --force`, then add the GitHub marketplace again. This also uninstalls plugins from that marketplace, so continue only if removal succeeds.
- **Uninstall:** `copilot plugin uninstall nexo-ai@nexo-ai-marketplace` and `copilot plugin uninstall tokeneconomizer@nexo-ai-marketplace`, then `copilot plugin marketplace remove nexo-ai-marketplace`.

## VS Code and the Copilot app

**VS Code:** run **Chat: Open Customizations**, choose the **Copilot** harness, and open **Plugins**. Plugins installed by the CLI are discovered automatically. To install manually, choose **+** beside **User** or **Workspace** and enter the absolute path to this `plugin` directory. Enable `chat.plugins.enabled` if needed, then start a new session. Local installs may be cached, so reinstall after editing the package.

**GitHub Copilot app:** open **Customize** > **Installed** and check that `nexo-ai` is present and enabled. If it is missing, add `https://github.com/piotrmaliga-git/nexo-ai` in **Customize** > marketplace settings, search for `nexo-ai`, and select **Install**.

## Verify and use

In a fresh session, check that:

- the plugins `nexo-ai` and `tokeneconomizer` are enabled;
- the Orchestrator and Executor agents and the seven skills appear;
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
- The agent profiles require specific models and may not run if your client or account cannot provide them.
- Project or user customizations with the same names can take precedence.

## Maintain the package

**Source of truth:** `.github/agents/`, `.github/skills/`, and `.mcp.json` at the repository root.

When you change a source file:

1. Copy the changed agent, or the whole skill directory, into the plugin. Skills must be immediate subdirectories of `plugin/skills/`.
2. Keep the GitHub endpoint URL in `plugin/mcp.json` the same as in `.mcp.json`. Only `type` differs on purpose: `http` in the repository, `streamable-http` in the Agent Plugins schema.
3. Bump the pinned Playwright and Chrome DevTools versions deliberately, and update `plugin/test_plugin.py` to match.

When you release:

1. Update the version in the plugin manifest and in both marketplace catalogs.
2. Keep the TokenEconomizer entry pinned to a commit SHA in both catalogs.

Check everything from the repository root:

```powershell
uv run --with pytest --with pyyaml python -m pytest plugin\test_plugin.py tests -q
```

These checks detect drift in bundled files. They do not test runtime discovery or model behavior, so verify in a real client session. For scenario evaluation, see the [evaluator guides](../README.md#evaluating-an-agent-or-skill).
