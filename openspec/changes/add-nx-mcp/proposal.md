## Why

Nx MCP is a supported MCP integration that must be configured as an active server in both the repository-root `.mcp.json` and the bundled `plugin/mcp.json`. The previous opt-in-only interpretation conflicts with the user's clarified decision. Nexo AI therefore SHALL ship the `nx-mcp` stdio entry in both active formats while preserving every existing server and accurately distinguishing configured MCP entries from live connectivity.

## What Changes

- Configure `nx-mcp` actively in `.mcp.json` and `plugin/mcp.json`. Each entry SHALL use `"type": "stdio"`, `"command": "npx"`, and `"args": ["nx", "mcp"]`, with no credentials.
- Preserve all existing entries and settings in both active configurations, including GitHub, Vercel, Netlify, and bundled Playwright and Chrome DevTools. Keep the plugin bundled MCP schema and all format-specific settings.
- Update `README.md` and `plugin/README.md` to describe Nx MCP as active configuration, not as opt-in-only and not as guaranteed runtime connectivity. Document Nx 21.4+ and `npx nx mcp`, default stdio/minimal mode, workspace-path-dependent tool availability, Nx Cloud workspace connection requirements, and the older-Nx `npx nx-mcp@latest` alternative.
- Keep consistent descriptions in `plugin.json`, `plugin/plugin.json`, `.github/plugin/marketplace.json`, and `plugin/.github/plugin/marketplace.json`. Metadata SHALL describe the Nx configuration accurately and SHALL NOT imply successful live connection.
- Existing optional example files may be retained or simplified, but they SHALL NOT contradict active configuration or existing server coverage.
- Add focused regression tests for active entries and metadata, then run the focused tests, full suite, and strict OpenSpec validation.

## Capabilities

### New Capabilities
- `add-nx-mcp`: active Nx MCP configuration in both formats, accurate documentation and metadata, and regression coverage.

### Modified Capabilities

None.

## Sources and decisions

- `README.md` establishes the root MCP catalog and user-facing caveats.
- `plugin/README.md` establishes plugin MCP documentation, requirements, verification guidance, and the existing server catalog.
- `openspec/config.yaml` specifies the project context and full test command.
- `.mcp.json` establishes the active root MCP format and existing GitHub, Vercel, and Netlify entries.
- `plugin/mcp.json` establishes the active bundled MCP format, its MCP schema, and existing GitHub, Vercel, Netlify, Playwright, and Chrome DevTools entries.
- `plugin/test_plugin.py` establishes plugin-consistency and MCP regression-test conventions.
- `plugin.json` and `plugin/plugin.json` establish the root and bundled plugin descriptions and manifests.
- `.github/plugin/marketplace.json` and `plugin/.github/plugin/marketplace.json` establish marketplace metadata and source paths.
- [Nx MCP reference](https://nx.dev/docs/reference/nx-mcp) documents the Nx 21.4+ command, default stdio/minimal behavior, workspace-path behavior, and Nx Cloud tool requirements.
- The user's clarified decision requires Nx MCP to be configured actively in both root `.mcp.json` and plugin `plugin/mcp.json`, rather than merely provided as an opt-in setup.

`docs/implementation-plan.md` is absent. `docs/business/**` and `docs/technical/**` are absent. These documents are missing and no requirements are invented or inferred from them.

## Impact

Implementation SHALL update the two active MCP configuration files, product and plugin documentation, the four named plugin/marketplace metadata files, and focused additions to `plugin/test_plugin.py`. Existing optional examples may remain as reference files or be simplified; they SHALL not be the mechanism by which Nx becomes active. No Nx credentials or secrets are bundled. Active configuration does not guarantee that Nx MCP is reachable or that Copilot selects or uses it.
