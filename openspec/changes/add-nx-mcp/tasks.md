## 1. Active MCP configuration

- [x] 1.1 Add an `"nx-mcp"` entry to the active root `.mcp.json` under `mcpServers` with exactly `"type": "stdio"`, `"command": "npx"`, and `"args": ["nx", "mcp"]`; preserve GitHub, Vercel, and Netlify entries and settings with no credentials.
- [x] 1.2 Add an `"nx-mcp"` entry to the active bundled `plugin/mcp.json` under `mcpServers` with exactly `"type": "stdio"`, `"command": "npx"`, and `"args": ["nx", "mcp"]`; preserve the MCP schema and GitHub, Vercel, Netlify, Playwright, and Chrome DevTools entries and settings with no credentials.
- [x] 1.3 Retain or simplify existing optional Nx example files only if they match the active entry format and do not imply that active configuration is opt-in-only.

## 2. Documentation and metadata

- [x] 2.1 Update `README.md` to state that Nx MCP is actively configured in the root MCP configuration, explain the Nx 21.4+ command and default stdio/minimal behavior, and link to https://nx.dev/docs/reference/nx-mcp.
- [x] 2.2 Update `plugin/README.md` to state that Nx MCP is actively configured in the plugin MCP configuration, describe workspace-path-dependent tools and Nx Cloud requirements, and identify `npx nx-mcp@latest` for older Nx versions.
- [x] 2.3 Update both documentation files to state that configuration does not guarantee runtime connection or tool availability and that the active server runs against a suitable Nx workspace where discovered.
- [x] 2.4 Update `plugin.json`, `plugin/plugin.json`, `.github/plugin/marketplace.json`, and `plugin/.github/plugin/marketplace.json` consistently so Nx is described as actively configured while live connectivity remains explicitly not guaranteed.

## 3. Regression coverage

- [x] 3.1 Extend `plugin/test_plugin.py` to verify that both active configurations contain the exact `nx-mcp` stdio entry and no credential fields, while preserving all existing server entries and format-specific settings.
- [x] 3.2 Retain or add checks for GitHub, Vercel, Netlify, bundled browsers, optional examples, metadata consistency, and prior plugin consistency coverage.
- [x] 3.3 Run the focused plugin test command: `uv run --with pytest --with pyyaml python -m pytest plugin\test_plugin.py -q`.
- [x] 3.4 Run the full suite: `uv run --with pytest --with pyyaml python -m pytest plugin\test_plugin.py tests -q`.
- [x] 3.5 Run strict OpenSpec validation on Windows: `npx.cmd --yes @fission-ai/openspec@latest validate add-nx-mcp --strict`.
