## ADDED Requirements

### Requirement: Postman remote MCP is actively configured in both formats
The root `.mcp.json` SHALL configure `postman` at `https://mcp.postman.com/minimal` using `http`; `plugin/mcp.json` SHALL use `streamable-http`. Neither entry SHALL contain credentials, and existing servers and settings SHALL be preserved.

Sources: `.mcp.json`, `plugin/mcp.json`; official Postman sources and confirmed endpoint decision are cited in `proposal.md`.

#### Scenario: Root and bundled configuration are inspected
- **WHEN** the active root and bundled MCP configurations are inspected
- **THEN** both SHALL contain `postman` at `https://mcp.postman.com/minimal`, using `http` in `.mcp.json` and `streamable-http` in `plugin/mcp.json`, without credentials

#### Scenario: Existing MCP servers are checked
- **WHEN** Postman is added to the active configurations
- **THEN** all preexisting server entries and format-specific settings SHALL remain unchanged

### Requirement: Postman authentication and region limits are accurately described
Documentation SHALL identify the active endpoint as US-region and minimal. It SHALL explain client-managed OAuth (client discovery, DCR, and PKCE), optional US API key, no bundled credentials, and the separate EU endpoint's API-key requirement.

Sources: `README.md`, `plugin/README.md`; official Postman source and confirmed regional/authentication decisions are cited in `proposal.md`.

#### Scenario: User reads authentication and region guidance
- **WHEN** a user reads either MCP catalog
- **THEN** it SHALL explain client-managed OAuth and no bundled credentials, and SHALL distinguish the US endpoint from the EU endpoint and its API-key requirement

#### Scenario: Active configuration is inspected for secrets
- **WHEN** either active Postman configuration is inspected
- **THEN** it SHALL contain no API key, authorization value, token, password, or secret

### Requirement: Postman tool scope, safety, and limitations are documented
Both READMEs SHALL describe the default minimal tool set, variable availability and permissions, and no guarantee of collection-test execution or connection. They SHALL advise safe workspace/access selection, reviewing changes, and protecting sensitive values and secrets; they SHALL NOT describe Postman MCP as read-only.

Sources: `README.md`, `plugin/README.md`; official Postman sources and confirmed scope/safety decisions are cited in `proposal.md`.

#### Scenario: User reads Postman capability and safety guidance
- **WHEN** a user reads either MCP catalog
- **THEN** it SHALL describe minimal scope and variable availability, shall not guarantee collection-test execution, and shall advise safe workspace/access selection, review of changes, and protection of sensitive environment values and secrets

#### Scenario: Runtime behavior is described
- **WHEN** the documentation describes the active Postman server
- **THEN** it SHALL distinguish configuration from runtime availability and SHALL NOT imply that the integration is read-only

### Requirement: Alternative deployment guidance is linked
Both READMEs SHALL link to the official Postman overview, remote-server, and tips pages. They SHALL identify the local-server alternative for internal APIs or security/network requirements without inventing its configuration.

Sources: `README.md`, `plugin/README.md`; exact official Postman URLs and confirmed local-server advice are cited in `proposal.md`.

#### Scenario: User reviews alternatives
- **WHEN** a user has internal APIs or security/network requirements
- **THEN** documentation SHALL identify the local-server alternative and link to Postman's official guidance without presenting it as the active remote configuration

### Requirement: Postman metadata is consistent
The Nexo AI descriptions in `plugin.json`, `plugin/plugin.json`, `.github/plugin/marketplace.json`, and `plugin/.github/plugin/marketplace.json` SHALL consistently include Postman. The plugin manifests SHALL remain equal, and metadata SHALL NOT promise runtime connectivity.

Sources: `plugin.json`, `plugin/plugin.json`, `.github/plugin/marketplace.json`, `plugin/.github/plugin/marketplace.json`, and `plugin/test_plugin.py`.

#### Scenario: Plugin and marketplace descriptions are inspected
- **WHEN** the Nexo AI manifests and marketplace entries are inspected
- **THEN** all four descriptions SHALL consistently include Postman and existing integrations, the two plugin manifests SHALL be equal, and no description SHALL guarantee a live connection

### Requirement: Postman MCP regression coverage is added
`plugin/test_plugin.py` SHALL check the Postman endpoint and transports, credential absence, existing-server preservation, and metadata consistency.

Sources: `plugin/test_plugin.py`, `.mcp.json`, `plugin/mcp.json`, `plugin.json`, `plugin/plugin.json`, `.github/plugin/marketplace.json`, `plugin/.github/plugin/marketplace.json`, and prior MCP conventions in `openspec/changes/add-netlify-mcp/` and `openspec/changes/add-nx-mcp/`.

#### Scenario: Focused plugin tests inspect Postman configuration
- **WHEN** the plugin regression tests run against the updated files
- **THEN** they SHALL check the exact endpoint and correct transport in both formats, credential absence, preservation of existing servers, and consistent plugin metadata
