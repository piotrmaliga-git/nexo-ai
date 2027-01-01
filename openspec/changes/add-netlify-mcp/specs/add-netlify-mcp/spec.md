## ADDED Requirements

### Requirement: Netlify remote MCP configuration
Both MCP configurations SHALL include `netlify` at `https://mcp.netlify.com/mcp`, using `http` in `.mcp.json` and `streamable-http` in `plugin/mcp.json`. Neither entry SHALL contain credentials, secrets, or credential fields.

Sources: `.mcp.json`, `plugin/mcp.json`, and the Orchestrator handoff's first-party Netlify endpoint and authentication decisions.

#### Scenario: Configuration is inspected
- **WHEN** a user inspects the root and bundled MCP configurations
- **THEN** both SHALL include `netlify` at `https://mcp.netlify.com/mcp`, with `http` in the root and `streamable-http` in the bundle, and neither entry SHALL contain credentials, secrets, or credential fields

### Requirement: Netlify MCP authentication
Netlify MCP authentication SHALL use OAuth authorization-code flow with PKCE and SHALL be managed by the client. Credentials SHALL NOT be bundled in configuration.

Sources: Orchestrator handoff's confirmed Netlify authentication decisions.

#### Scenario: Client authenticates
- **WHEN** authentication is required for a Netlify MCP connection
- **THEN** the client SHALL manage OAuth authorization-code authentication with PKCE and the configuration SHALL NOT supply credentials

### Requirement: Netlify endpoint and transport scope
The Netlify integration SHALL NOT configure the legacy endpoint or require standalone SSE.

Sources: Orchestrator handoff's confirmed Netlify endpoint and transport decisions.

#### Scenario: Transport is selected
- **WHEN** Netlify MCP is configured
- **THEN** the root configuration SHALL use `http` and the bundled configuration SHALL use `streamable-http`

#### Scenario: Legacy and SSE alternatives are considered
- **WHEN** the Netlify integration is implemented
- **THEN** it SHALL use the specified remote MCP endpoint without configuring the legacy endpoint or requiring standalone SSE

### Requirement: Existing MCP configurations are preserved
Adding Netlify SHALL preserve the existing Vercel configuration, the GitHub read-only endpoint and root and bundled format-specific transport patterns, and the bundled Playwright and Chrome DevTools server configurations. The root configuration SHALL NOT be required to duplicate the bundled browser servers.

Sources: `.mcp.json`, `plugin/mcp.json`, and `plugin/test_plugin.py`.

#### Scenario: Existing servers are checked
- **WHEN** Netlify is added
- **THEN** Vercel and GitHub SHALL retain their existing endpoints and transport conventions, and the bundled browser server configurations SHALL remain unchanged

### Requirement: Netlify integration documentation
Both README MCP catalogs SHALL list Netlify's purpose and OAuth authorization-code flow with PKCE, explain that authentication is client-managed, and state that credentials are not bundled. The documentation SHALL NOT imply configuration guarantees a connection.

Sources: `README.md`, `plugin/README.md`, and the Orchestrator handoff's confirmed authentication decisions.

#### Scenario: A user reads the MCP catalogs
- **WHEN** a user reads either MCP catalog
- **THEN** it SHALL describe Netlify as an option for Netlify platform context through MCP, explain OAuth authorization-code authentication with PKCE and client-managed authentication, and make clear that credentials are not bundled

#### Scenario: A user verifies the plugin
- **WHEN** a user reads the plugin requirements and verification guidance
- **THEN** it SHALL include Netlify and MUST NOT promise a connected server merely because it is configured

### Requirement: Consistent plugin metadata
The Nexo AI descriptions in `plugin.json`, `plugin/plugin.json`, `.github/plugin/marketplace.json`, and `plugin/.github/plugin/marketplace.json` SHALL consistently include Netlify alongside the existing MCP integrations. The root and bundled plugin manifests SHALL remain equal.

Sources: `plugin.json`, `plugin/plugin.json`, `.github/plugin/marketplace.json`, `plugin/.github/plugin/marketplace.json`, and `plugin/test_plugin.py`.

#### Scenario: Plugin descriptions are inspected
- **WHEN** the plugin manifests and marketplace entries are inspected
- **THEN** their Nexo AI descriptions SHALL consistently list Netlify and the existing integrations, and the two plugin manifests SHALL be equal

### Requirement: Focused MCP regression coverage
`plugin/test_plugin.py` SHALL test Netlify's presence, endpoint, transport per configuration, and absence of credential or secret fields. It SHALL retain coverage of Vercel, the GitHub read-only endpoint, bundled pinned browser servers, and consistent Nexo AI descriptions.

Sources: `plugin/test_plugin.py`, `.mcp.json`, `plugin/mcp.json`, and the Orchestrator handoff's acceptance decisions.

#### Scenario: Plugin tests run
- **WHEN** the plugin tests run against the updated configurations and metadata
- **THEN** they SHALL check both Netlify entries, credential-free configuration, the existing Vercel, GitHub and browser behavior, and consistent descriptions
