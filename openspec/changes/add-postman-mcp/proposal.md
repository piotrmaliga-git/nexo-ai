## Why

Nexo AI already actively configures remote MCP integrations in its root and bundled plugin configurations. Adding Postman MCP in both established formats gives users access to Postman workspace context while documenting its region, authentication, tool-scope, and safety limitations without including credentials.

## What Changes

- Add Postman MCP at Postman's US minimal endpoint to both active configurations, using the existing root `http` and bundled `streamable-http` conventions.
- Document the minimal tool set, client-managed OAuth, lack of bundled credentials, safe workspace/access selection, review of changes, and limits on tool availability and collection-test execution.
- Document the separate EU endpoint and API-key requirement, and link to Postman's guidance on alternatives including local-server use for internal APIs or network/security needs.
- Update plugin descriptions and regression tests while preserving existing servers and configuration formats.

## Capabilities

### New Capabilities
- `add-postman-mcp`: active Postman MCP configuration, accurate user and plugin documentation, consistent metadata, and regression coverage.

### Modified Capabilities

None.

## Sources and decisions

Repository sources:

- `README.md` and `plugin/README.md` establish the product and plugin MCP catalogs, documentation conventions, and runtime-availability caveats.
- `.mcp.json` and `plugin/mcp.json` establish the active root and bundled formats, including the `http` and `streamable-http` transport conventions and existing server entries.
- `plugin/test_plugin.py` establishes focused checks for MCP endpoints, transports, credential absence, existing-server preservation, and metadata consistency.
- `plugin.json`, `plugin/plugin.json`, `.github/plugin/marketplace.json`, and `plugin/.github/plugin/marketplace.json` contain the plugin descriptions that must remain consistent.
- `openspec/config.yaml` specifies the repository's full test command.
- `openspec/changes/add-netlify-mcp/{proposal.md,tasks.md,specs/add-netlify-mcp/spec.md}` and `openspec/changes/add-nx-mcp/{proposal.md,tasks.md,specs/add-nx-mcp/spec.md}` establish recent bounded MCP-change conventions for source tracing, scenarios, preservation, testing, and strict validation.

Official Postman sources:

- [Postman MCP server overview](https://learning.postman.com/docs/reference/postman-api/postman-mcp-server/overview/)
- [Postman remote MCP server](https://learning.postman.com/docs/reference/postman-api/postman-mcp-server/postman-mcp-remote-server/)
- [Postman MCP server tips](https://learning.postman.com/docs/reference/postman-api/postman-mcp-server/postman-mcp-server-tips/)

The handoff confirms the US endpoint `https://mcp.postman.com/minimal` is Postman's default minimal tool configuration; the remote server uses streamable HTTP, supports client-managed OAuth (client discovery, DCR, and PKCE), and optionally accepts an API key. It confirms that the EU region requires an API key and a separate endpoint. No credentials are to be included. The handoff also confirms that tool availability, permissions, and runtime can vary; minimal mode does not guarantee collection-test execution; users should choose a safe workspace/access scope, review changes, avoid exposing sensitive environment values or secrets, and consider Postman's local server for internal APIs or security/network needs. These Postman-specific facts are based on the handoff and official documentation, not inferred from repository files.

`docs/implementation-plan.md`, `docs/business/**`, and `docs/technical/**` are absent. They provide no source requirements for this change; none are invented or inferred.

## Impact

Implementation is scoped to `.mcp.json`, `plugin/mcp.json`, `README.md`, `plugin/README.md`, `plugin.json`, `plugin/plugin.json`, `.github/plugin/marketplace.json`, `plugin/.github/plugin/marketplace.json`, and focused additions to `plugin/test_plugin.py`. Existing MCP servers and format-specific settings must be preserved. Product-code changes, credentials, and a guarantee of live connectivity or collection-test execution are out of scope.
