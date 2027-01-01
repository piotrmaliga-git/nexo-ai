## 1. MCP configuration

- [x] 1.1 Add Vercel at `https://mcp.vercel.com` to `.mcp.json` using `http` and to `plugin/mcp.json` using `streamable-http`, without secrets or credential fields.
- [x] 1.2 Preserve the existing GitHub and bundled browser configurations and their format-specific conventions.

## 2. Documentation and metadata

- [x] 2.1 Update `README.md` and `plugin/README.md` to list Vercel's purpose, OAuth/authentication requirement, client-managed authentication and policy controls, including applicable plugin catalog, requirements and verification text.
- [x] 2.2 Update the Nexo AI descriptions consistently in `plugin.json`, `plugin/plugin.json`, `.github/plugin/marketplace.json`, and `plugin/.github/plugin/marketplace.json`.

## 3. Tests and validation

- [x] 3.1 Extend `plugin/test_plugin.py` to cover Vercel's endpoint, both transports, absence of secret or credential fields, existing GitHub and browser configurations, and metadata consistency.
- [x] 3.2 Run `uv run --with pytest --with pyyaml python -m pytest plugin\test_plugin.py -q` and the full suite `uv run --with pytest --with pyyaml python -m pytest plugin\test_plugin.py tests -q`.
- [x] 3.3 Run `npx.cmd --yes @fission-ai/openspec@latest validate add-vercel-mcp --strict` on Windows and verify every scenario against the implementation.
