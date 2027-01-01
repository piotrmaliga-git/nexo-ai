## 1. Active MCP configuration

- [x] 1.1 Add `postman` at `https://mcp.postman.com/minimal` to `.mcp.json` using `http` and to `plugin/mcp.json` using `streamable-http`; include no credentials or secret values.
- [x] 1.2 Preserve all existing server entries, settings, and format-specific configuration in both files.

## 2. Documentation and metadata

- [x] 2.1 Update `README.md` and `plugin/README.md` to describe the US-region minimal endpoint and scope, client-managed OAuth (client discovery, DCR, and PKCE), absence of bundled credentials, variable tool availability/permissions, and lack of guaranteed collection-test execution or live connectivity.
- [x] 2.2 Document safe workspace and access selection, reviewing changes, and avoiding exposure of sensitive environment values and secrets; clarify that Postman MCP is not read-only.
- [x] 2.3 Link the official Postman documentation and explain that EU uses a separate endpoint and requires an API key; mention Postman's local-server alternative for internal APIs or security/network requirements.
- [x] 2.4 Update `plugin.json`, `plugin/plugin.json`, `.github/plugin/marketplace.json`, and `plugin/.github/plugin/marketplace.json` consistently to include Postman and avoid claims of guaranteed runtime connection.

## 3. Regression coverage and validation

- [x] 3.1 Extend `plugin/test_plugin.py` to verify the exact Postman endpoint and transport in both configurations, absence of credentials, preservation of existing servers, and metadata consistency.
- [x] 3.2 Run focused plugin tests: `uv run --with pytest --with pyyaml python -m pytest plugin\test_plugin.py -q`.
- [x] 3.3 Run the full suite: `uv run --with pytest --with pyyaml python -m pytest plugin\test_plugin.py tests -q`.
- [x] 3.4 Validate the change on Windows: `npx.cmd --yes @fission-ai/openspec@latest validate add-postman-mcp --strict`.
