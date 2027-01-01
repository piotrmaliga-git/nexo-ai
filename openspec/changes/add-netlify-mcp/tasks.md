## 1. MCP configuration

- [x] 1.1 Add Netlify at `https://mcp.netlify.com/mcp` to `.mcp.json` using `http` and to `plugin/mcp.json` using `streamable-http`, without secrets or credential fields.
- [x] 1.2 Preserve all existing Vercel and GitHub entries and the bundled browser server configurations and their format-specific conventions. Do not configure the legacy endpoint or require standalone SSE.

## 2. Documentation and metadata

- [x] 2.1 Update `README.md` and `plugin/README.md` to list Netlify's purpose and OAuth authorization-code flow with PKCE, explain that authentication is client-managed and no credentials are bundled, and retain any applicable policy controls and accurate connection caveats.
- [x] 2.2 Update the Nexo AI descriptions consistently in `plugin.json`, `plugin/plugin.json`, `.github/plugin/marketplace.json`, and `plugin/.github/plugin/marketplace.json`.

## 3. Tests and validation

- [x] 3.1 Extend `plugin/test_plugin.py` to cover Netlify's endpoint, both transports, absence of secret or credential fields, preservation of Vercel, GitHub and browser configurations, and metadata consistency.
- [x] 3.2 Run the focused plugin test command `uv run --with pytest --with pyyaml python -m pytest plugin\test_plugin.py -q` and the full suite `uv run --with pytest --with pyyaml python -m pytest plugin\test_plugin.py tests -q`.
- [x] 3.3 Validate the change with `npx.cmd --yes @fission-ai/openspec@latest validate add-netlify-mcp --strict` on Windows and verify each scenario against the implementation.
