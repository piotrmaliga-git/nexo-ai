## Why

Nexo AI already documents and packages Vercel MCP, but does not offer Netlify MCP as an option. This bounded follow-up adds Netlify through the existing remote MCP patterns without bundling credentials or changing existing integrations.

## What Changes

- Add Netlify MCP at `https://mcp.netlify.com/mcp` to the root and bundled configurations, using their established transport conventions.
- Document its purpose and OAuth authorization-code authentication with PKCE, managed by the client; include no credentials.
- Update plugin metadata and focused tests while preserving Vercel, GitHub, and browser configurations.

## Capabilities

### New Capabilities
- `add-netlify-mcp`: Netlify MCP configuration, documentation, metadata, and regression coverage.

### Modified Capabilities

None.

## Sources and decisions

- `README.md` and `plugin/README.md` provide the MCP catalog, requirements, and documentation conventions.
- `openspec/config.yaml` defines the project context and full test command.
- `.mcp.json` and `plugin/mcp.json` establish root and bundled MCP transport patterns and existing server configurations.
- `plugin/test_plugin.py` establishes plugin consistency and MCP regression checks.
- `plugin.json`, `plugin/plugin.json`, `.github/plugin/marketplace.json`, and `plugin/.github/plugin/marketplace.json` contain the descriptions to keep consistent.
- `openspec/changes/add-vercel-mcp/proposal.md`, `openspec/changes/add-vercel-mcp/tasks.md`, and `openspec/changes/add-vercel-mcp/specs/add-vercel-mcp/spec.md` are the bounded integration's change-format and acceptance-criteria references.
- The Orchestrator handoff confirms the official Netlify MCP endpoint `https://mcp.netlify.com/mcp` on Netlify's first-party `netlify.com` host, HTTP/streamable HTTP transport, OAuth authorization-code flow with PKCE and client-managed authentication, and the absence of bundled credentials. The legacy endpoint is explicitly excluded. No standalone SSE configuration is required.

`docs/implementation-plan.md`, `docs/business/**`, and `docs/technical/**` are absent; no requirements are inferred from them. The official endpoint and integration decisions above come from the handoff, not from the repository documents.

## Impact

The implementation specified by this change affects `.mcp.json`, `plugin/mcp.json`, `README.md`, `plugin/README.md`, `plugin.json`, `plugin/plugin.json`, `.github/plugin/marketplace.json`, `plugin/.github/plugin/marketplace.json`, and `plugin/test_plugin.py`. The implementation must preserve all existing Vercel, GitHub, and browser configurations. Authentication remains client-managed; credential provisioning, configuration of the legacy endpoint, and standalone SSE support are out of scope.
