## Why

Nexo AI documents and packages MCP integrations, but does not offer Vercel MCP as a product-facing option. This change adds it using the existing remote-server configuration pattern without bundling credentials.

## What Changes

- Add Vercel MCP at `https://mcp.vercel.com` to the root and bundled configurations, using each format's existing HTTP transport convention.
- Document its purpose, OAuth/authentication requirement, client-managed authentication, and applicable policy controls.
- Update plugin and marketplace descriptions and focused tests while preserving existing GitHub and browser server configurations.

## Capabilities

### New Capabilities
- `add-vercel-mcp`: Vercel MCP configuration, documentation, metadata, and regression coverage.

### Modified Capabilities

None.

## Sources and decisions

- `README.md` and `plugin/README.md` provide the MCP catalog, requirements, and documentation conventions.
- `openspec/config.yaml` defines project context and the full test command.
- `.mcp.json` and `plugin/mcp.json` establish the root and bundled transport patterns and existing servers.
- `plugin/test_plugin.py` establishes plugin consistency and MCP regression checks.
- `plugin.json`, `plugin/plugin.json`, `.github/plugin/marketplace.json`, and `plugin/.github/plugin/marketplace.json` contain the descriptions to keep consistent.
- `openspec/changes/enforce-implementation-workflow/` is a format reference only.
- The Orchestrator handoff supplies the Vercel endpoint, transport choices, authentication and policy constraints, and acceptance criteria; these are not inferred from the existing files.

`docs/implementation-plan.md`, `docs/business/**`, and `docs/technical/**` are absent; no requirements are inferred from them.

## Impact

Implementation affects the two MCP configuration files, both READMEs, both plugin manifests, both marketplace descriptions, and focused plugin tests. Authentication remains client-managed; credential provisioning, changes to existing server behavior, and changes to application code beyond this integration are out of scope.
