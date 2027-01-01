## ADDED Requirements

### Requirement: Vercel remote MCP configuration
Both MCP configurations SHALL include `vercel` at `https://mcp.vercel.com`, using `http` in `.mcp.json` and `streamable-http` in `plugin/mcp.json`. Neither entry SHALL contain credentials, secrets, or credential fields. Authentication SHALL remain client-managed and policy-controlled.

Sources: `.mcp.json`, `plugin/mcp.json`, and Orchestrator decisions.

#### Scenario: Configuration is inspected
- **WHEN** a user inspects the root and bundled MCP configurations
- **THEN** both SHALL include `vercel` at `https://mcp.vercel.com`, with `http` in the root and `streamable-http` in the bundle, and neither entry SHALL contain credentials, secrets, or credential fields

#### Scenario: Authentication is needed
- **WHEN** a client connects to Vercel MCP and authentication or policy approval is required
- **THEN** authentication SHALL be managed by the client and subject to applicable policy controls rather than credentials bundled in configuration

### Requirement: Existing MCP configurations are preserved
The existing GitHub configuration SHALL retain its read-only endpoint and the root and bundled format-specific transport patterns. The bundled Playwright and Chrome DevTools server configurations SHALL retain their existing pinned commands and arguments. The root configuration SHALL NOT be required to duplicate the bundled browser servers.

Sources: `.mcp.json`, `plugin/mcp.json`, and `plugin/test_plugin.py`.

#### Scenario: Existing servers are checked
- **WHEN** Vercel is added
- **THEN** GitHub SHALL retain its read-only endpoint and existing transport conventions, and the bundled browser server configurations SHALL remain unchanged

### Requirement: Vercel integration documentation
Both README MCP catalogs SHALL list Vercel's purpose and OAuth/authentication requirement and explain client-managed authentication and policy controls. The plugin documentation SHALL include Vercel in its requirements and verification guidance and MUST NOT imply configuration guarantees a connection.

Sources: `README.md`, `plugin/README.md`, and Orchestrator acceptance criteria.

#### Scenario: A user reads the MCP catalogs
- **WHEN** a user reads either MCP catalog
- **THEN** it SHALL describe Vercel as an option for Vercel platform context through MCP, its OAuth/authentication requirement, client-managed authentication, and applicable policy controls

#### Scenario: A user verifies the plugin
- **WHEN** a user reads the plugin requirements and verification guidance
- **THEN** it SHALL include Vercel and MUST NOT promise a connected server merely because it is configured

### Requirement: Consistent plugin metadata
The Nexo AI descriptions in `plugin.json`, `plugin/plugin.json`, `.github/plugin/marketplace.json`, and `plugin/.github/plugin/marketplace.json` SHALL consistently include Vercel alongside the existing MCP integrations. The root and bundled plugin manifests SHALL remain equal.

Sources: `plugin.json`, `plugin/plugin.json`, `.github/plugin/marketplace.json`, `plugin/.github/plugin/marketplace.json`, and `plugin/test_plugin.py`.

#### Scenario: Plugin descriptions are inspected
- **WHEN** the plugin manifests and marketplace entries are inspected
- **THEN** their Nexo AI descriptions SHALL consistently list Vercel and the existing integrations, and the two plugin manifests SHALL be equal

### Requirement: Focused MCP regression coverage
`plugin/test_plugin.py` SHALL test Vercel's presence, endpoint, transport per configuration, and absence of credential or secret fields. It SHALL retain coverage of the GitHub read-only endpoint and bundled pinned browser servers and SHALL test consistent Nexo AI descriptions.

Sources: `plugin/test_plugin.py`, `.mcp.json`, `plugin/mcp.json`, and the Orchestrator's acceptance criteria.

#### Scenario: Plugin tests run
- **WHEN** the plugin tests run against the updated configurations and metadata
- **THEN** they SHALL check both Vercel entries, credential-free configuration, existing GitHub and browser behavior, and consistent descriptions
