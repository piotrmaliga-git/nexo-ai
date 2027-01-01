---
name: e2e
description: Implement or update Playwright E2E tests using the target project's conventions and browser acceptance requirements.
---

# Playwright E2E tests

Use this skill when implementing, updating, or validating automated browser tests. Read the target project's testing and architecture documents when present, plus the applicable acceptance criteria.

1. Inspect the existing Playwright configuration, scripts, fixtures, and related specs before changing them. If the root application or Playwright suite is not scaffolded, report the limitation; do not invent commands, selectors, or product behavior.
2. Follow the project's test layout and fixture conventions. Where it uses page objects, encapsulate locators and user actions in focused objects using the test's own Playwright `Page`. Keep scenario-specific assertions in specs. Create component objects or fixtures only when useful.
3. Use accessible locators where practical and stable test IDs where semantic selectors are unavailable or ambiguous. Avoid styling classes and brittle DOM structure. Make locale-specific expectations explicit without duplicating page objects.
4. Isolate tests and seed required state explicitly; do not rely on execution order or state from another test. Mock external submissions at the network layer, including success and error paths where relevant; never submit to a real provider.
5. Cover observable behavior and relevant failures. For retry flows check preserved input, request count and final success. Preserve the target project's console, hydration or prerender checks where applicable. Interactive MCP exploration is not an automated test result.
6. Run the smallest relevant existing Playwright command across the configurations required by the changed behavior. Report the actual command, results, failures and unverified criteria. Do not claim a gate passed when a check is unavailable or skipped.

Follow the target project's architecture rather than defaults suggested by an interactive tool.
