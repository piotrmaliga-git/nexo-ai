## ADDED Requirements

### Requirement: Nx MCP is active in both MCP configurations
The repository SHALL configure `nx-mcp` as an active server in both `.mcp.json` and `plugin/mcp.json`. The entry SHALL use type `stdio`, command `npx`, and args `["nx", "mcp"]`, and SHALL contain no credentials.

Sources: `.mcp.json`, `plugin/mcp.json`, [Nx MCP reference](https://nx.dev/docs/reference/nx-mcp), and the user's clarified decision.

#### Scenario: Root active configuration is inspected
- **WHEN** `.mcp.json` is inspected
- **THEN** `mcpServers["nx-mcp"]` SHALL equal `{"type":"stdio","command":"npx","args":["nx","mcp"]}` and GitHub, Vercel, and Netlify SHALL remain configured with their existing settings

#### Scenario: Bundled active configuration is inspected
- **WHEN** `plugin/mcp.json` is inspected
- **THEN** `mcpServers["nx-mcp"]` SHALL equal `{"type":"stdio","command":"npx","args":["nx","mcp"]}`, the existing bundled MCP schema SHALL remain intact, and GitHub, Vercel, Netlify, Playwright, and Chrome DevTools SHALL remain configured with their existing settings

#### Scenario: Credentials are inspected
- **WHEN** either active Nx entry or existing MCP server entry is inspected
- **THEN** no credential, secret, password, token, or authorization field SHALL be added

### Requirement: Existing MCP coverage is preserved
Adding Nx SHALL be additive and SHALL NOT replace or remove existing server entries or bundled browser MCP configuration.

Sources: `.mcp.json`, `plugin/mcp.json`, `plugin/test_plugin.py`, `plugin/README.md`, and `README.md`.

#### Scenario: Root server set is checked
- **WHEN** the root active server set is compared with the existing configuration
- **THEN** GitHub, Vercel, and Netlify SHALL remain and Nx SHALL be present without credentials

#### Scenario: Bundled server set is checked
- **WHEN** the bundled active server set is compared with the existing configuration
- **THEN** GitHub, Vercel, Netlify, Playwright, and Chrome DevTools SHALL remain and Nx SHALL be present with the existing bundled format and no credentials

### Requirement: Nx workspace behavior and limitations are documented accurately
The root and plugin documentation SHALL describe Nx 21.4+ and older Nx alternatives accurately, SHALL explain workspace discovery and tool limitations, and SHALL distinguish active configuration from runtime connectivity.

Sources: `README.md`, `plugin/README.md`, `.mcp.json`, `plugin/mcp.json`, and https://nx.dev/docs/reference/nx-mcp.

#### Scenario: Nx 21.4+ defaults are documented
- **WHEN** a user reads the Nx setup guidance
- **THEN** it SHALL identify `npx nx mcp` as the Nx 21.4+ command and SHALL state that stdio and minimal mode are the defaults

#### Scenario: Older Nx is documented
- **WHEN** a user is on an older Nx version
- **THEN** the documentation SHALL mention `npx nx-mcp@latest` as the older-version alternative without changing the `npx nx mcp` entry in active Nx 21.4+ configurations

#### Scenario: Workspace path limits are documented
- **WHEN** a user has not supplied a workspace path
- **THEN** the documentation SHALL state that Nx defaults to the current working directory, that only `nx_docs` and `nx_available_plugins` are available without a discovered workspace path, and that tool availability depends on the workspace

#### Scenario: Nx Cloud requirements are documented
- **WHEN** workspace or Nx Cloud tools are described
- **THEN** the documentation SHALL state that Nx Cloud tools require a workspace connected to Nx Cloud and SHALL not guarantee that workspace or cloud tools are available

#### Scenario: Active configuration is not overstated
- **WHEN** documentation describes Nx MCP as configured
- **THEN** it SHALL state that active configuration does not guarantee server connection, client selection, or runtime availability

### Requirement: Nx MCP metadata is accurate
The plugin and marketplace metadata SHALL describe Nx MCP as configured without guaranteeing connectivity.

Sources: `plugin.json`, `plugin/plugin.json`, and marketplace manifests.

#### Scenario: Plugin metadata is inspected
- **WHEN** the Nexo AI manifests and marketplace descriptions are inspected
- **THEN** all four descriptions SHALL match and SHALL indicate that Nx MCP is configured by the plugin or package; the root and bundled manifests SHALL be equal

#### Scenario: Runtime connectivity is described
- **WHEN** a metadata description or adjacent documentation is inspected
- **THEN** it SHALL not claim that the installed plugin guarantees MCP connection or availability

### Requirement: Focused Nx MCP regression coverage
`plugin/test_plugin.py` SHALL verify active Nx entries, exact server format and command, credential absence, preservation of existing MCP coverage, and metadata consistency.

Sources: `plugin/test_plugin.py`, `.mcp.json`, `plugin/mcp.json`, `plugin.json`, `plugin/plugin.json`, `.github/plugin/marketplace.json`, `plugin/.github/plugin/marketplace.json`, `README.md`, and `plugin/README.md`.

#### Scenario: Focused plugin tests run
- **WHEN** `plugin/test_plugin.py` runs
- **THEN** it SHALL check both active Nx entries, exact stdio command and args, absence of credentials, preservation of GitHub, Vercel, Netlify, and bundled browser servers, metadata consistency, and prior plugin consistency coverage

#### Scenario: Active configuration format is checked
- **WHEN** `plugin/test_plugin.py` inspects `.mcp.json` and `plugin/mcp.json`
- **THEN** it SHALL parse both as JSON and SHALL verify each `nx-mcp` entry equals the exact stdio, `npx`, `["nx","mcp"]` shape
