"""Check that the distributable plugin stays aligned with its source."""

import json
import unittest
from pathlib import Path


PLUGIN = Path(__file__).resolve().parent
ROOT = PLUGIN.parent


class PluginTests(unittest.TestCase):
    def test_manifest_and_marketplace(self):
        manifest = json.loads((PLUGIN / "plugin.json").read_text(encoding="utf-8"))
        root_manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(root_manifest, manifest)
        self.assertEqual(
            manifest["$schema"],
            "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
        )
        self.assertEqual(manifest["name"], "nexo-ai")
        for root, expected_source in ((ROOT, "./plugin"), (PLUGIN, "./")):
            with self.subTest(marketplace_root=root):
                marketplace = json.loads(
                    (root / ".github" / "plugin" / "marketplace.json").read_text(
                        encoding="utf-8"
                    )
                )
                self.assertEqual(marketplace["name"], "nexo-ai-marketplace")
                entry = marketplace["plugins"][0]
                self.assertEqual(entry["name"], manifest["name"])
                self.assertEqual(entry["version"], manifest["version"])
                self.assertEqual(entry["description"], manifest["description"])
                self.assertEqual(entry["source"], expected_source)
                self.assertEqual((root / entry["source"]).resolve(), PLUGIN)
                self.assertEqual(
                    marketplace["plugins"][1],
                    {
                        "name": "tokeneconomizer",
                        "description": (
                            "Micro-skills learned per repository, tool pruning of "
                            "tools a repository never uses, and a failure-loop guard."
                        ),
                        "source": {
                            "source": "github",
                            "repo": "microsoft/TokenEconomizer",
                            "ref": "7993da53b42288263e2837c96707a2fc30f90066",
                            "path": "plugin",
                        },
                    },
                )
        self.assertIn(
            "GitHub, Vercel, Netlify, Nx, Postman, Playwright, and Chrome DevTools",
            manifest["description"],
        )
        self.assertIn("Nx MCP is actively configured", manifest["description"])
        self.assertIn("runtime connection is not guaranteed", manifest["description"])

    def test_agents_and_skills_match_repository_sources(self):
        source_agents = ROOT / ".github" / "agents"
        bundled_agents = PLUGIN / "com.github.copilot" / "agents"
        agents = sorted(source_agents.glob("*.agent.md"))
        self.assertTrue(agents)
        self.assertEqual(
            {path.name for path in agents},
            {path.name for path in bundled_agents.glob("*.agent.md")},
        )
        for path in agents:
            with self.subTest(agent=path.name):
                self.assertEqual(path.read_bytes(), (bundled_agents / path.name).read_bytes())

        source_skills = sorted((ROOT / ".github" / "skills").rglob("SKILL.md"))
        bundled_skills = PLUGIN / "skills"
        self.assertTrue(source_skills)
        self.assertEqual(
            {path.parent.name for path in source_skills},
            {path.parent.name for path in bundled_skills.glob("*/SKILL.md")},
        )
        self.assertEqual(len(source_skills), len({path.parent.name for path in source_skills}))
        for path in source_skills:
            with self.subTest(skill=path.parent.name):
                source_dir = path.parent
                bundled_dir = bundled_skills / source_dir.name
                source_files = {
                    item.relative_to(source_dir)
                    for item in source_dir.rglob("*")
                    if item.is_file()
                }
                bundled_files = {
                    item.relative_to(bundled_dir)
                    for item in bundled_dir.rglob("*")
                    if item.is_file()
                }
                self.assertEqual(source_files, bundled_files)
                for relative_path in source_files:
                    self.assertEqual(
                        (source_dir / relative_path).read_bytes(),
                        (bundled_dir / relative_path).read_bytes(),
                    )

    def test_github_mcp_preserves_read_only_endpoint(self):
        source = json.loads((ROOT / ".mcp.json").read_text(encoding="utf-8"))
        bundled = json.loads((PLUGIN / "mcp.json").read_text(encoding="utf-8"))
        self.assertEqual(
            source["mcpServers"]["github"],
            {
                "type": "http",
                "url": "https://api.githubcopilot.com/mcp/readonly",
                "tools": ["*"],
            },
        )
        self.assertEqual(
            bundled["$schema"],
            "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json",
        )
        self.assertEqual(
            bundled["mcpServers"]["github"],
            {
                "type": "streamable-http",
                "url": "https://api.githubcopilot.com/mcp/readonly",
            },
        )

    def test_vercel_mcp_is_configured_without_credentials(self):
        source = json.loads((ROOT / ".mcp.json").read_text(encoding="utf-8"))
        bundled = json.loads((PLUGIN / "mcp.json").read_text(encoding="utf-8"))
        expected_url = "https://mcp.vercel.com"
        expected = (
            (source["mcpServers"]["vercel"], "http"),
            (bundled["mcpServers"]["vercel"], "streamable-http"),
        )
        for server, transport in expected:
            with self.subTest(transport=transport):
                self.assertEqual(server, {"type": transport, "url": expected_url})

    def test_netlify_mcp_is_configured_without_credentials(self):
        source = json.loads((ROOT / ".mcp.json").read_text(encoding="utf-8"))
        bundled = json.loads((PLUGIN / "mcp.json").read_text(encoding="utf-8"))
        expected_url = "https://mcp.netlify.com/mcp"
        expected = (
            (source["mcpServers"]["netlify"], "http"),
            (bundled["mcpServers"]["netlify"], "streamable-http"),
        )
        forbidden_fields = {
            "authorization",
            "credential",
            "credentials",
            "password",
            "secret",
            "token",
        }
        for server, transport in expected:
            with self.subTest(transport=transport):
                self.assertEqual(server, {"type": transport, "url": expected_url})
                self.assertFalse(forbidden_fields.intersection(server))

    def test_postman_mcp_is_configured_without_credentials(self):
        source = json.loads((ROOT / ".mcp.json").read_text(encoding="utf-8"))
        bundled = json.loads((PLUGIN / "mcp.json").read_text(encoding="utf-8"))
        expected_url = "https://mcp.postman.com/minimal"
        expected = (
            (source["mcpServers"]["postman"], "http"),
            (bundled["mcpServers"]["postman"], "streamable-http"),
        )
        forbidden_fields = {
            "authorization",
            "credential",
            "credentials",
            "password",
            "secret",
            "token",
        }
        for server, transport in expected:
            with self.subTest(transport=transport):
                self.assertEqual(server, {"type": transport, "url": expected_url})
                self.assertFalse(forbidden_fields.intersection(server))

    def test_plugin_includes_browser_mcp_servers_pinned(self):
        bundled = json.loads((PLUGIN / "mcp.json").read_text(encoding="utf-8"))
        servers = bundled["mcpServers"]
        self.assertEqual(
            set(servers),
            {
                "github",
                "vercel",
                "netlify",
                "postman",
                "nx-mcp",
                "playwright",
                "chrome-devtools",
            },
        )
        self.assertEqual(
            servers["playwright"],
            {
                "type": "stdio",
                "command": "npx",
                "args": ["-y", "@playwright/mcp@0.0.86"],
            },
        )
        self.assertEqual(
            servers["chrome-devtools"],
            {
                "type": "stdio",
                "command": "npx",
                "args": ["-y", "chrome-devtools-mcp@1.15.0"],
            },
        )

    def test_nx_examples_are_reference_snippets_and_have_expected_format(self):
        forbidden_fields = {
            "authorization",
            "credential",
            "credentials",
            "password",
            "secret",
            "token",
        }

        def assert_no_credentials(value):
            if isinstance(value, dict):
                self.assertFalse(forbidden_fields.intersection(value))
                for child in value.values():
                    assert_no_credentials(child)
            elif isinstance(value, list):
                for child in value:
                    assert_no_credentials(child)

        for path, has_schema in (
            (ROOT / "examples" / "nx-mcp.json", False),
            (PLUGIN / "examples" / "nx-mcp.json", True),
        ):
            with self.subTest(example=path):
                example = json.loads(path.read_text(encoding="utf-8"))
                if has_schema:
                    self.assertEqual(
                        example["$schema"],
                        "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json",
                    )
                else:
                    self.assertNotIn("$schema", example)
                self.assertEqual(set(example["mcpServers"]), {"nx-mcp"})
                self.assertEqual(
                    example["mcpServers"]["nx-mcp"],
                    {
                        "type": "stdio",
                        "command": "npx",
                        "args": ["nx", "mcp"],
                    },
                )
                assert_no_credentials(example)

    def test_active_mcp_configs_include_nx_and_preserve_existing_servers(self):
        source = json.loads((ROOT / ".mcp.json").read_text(encoding="utf-8"))
        bundled = json.loads((PLUGIN / "mcp.json").read_text(encoding="utf-8"))
        expected_nx = {
            "type": "stdio",
            "command": "npx",
            "args": ["nx", "mcp"],
        }
        forbidden_fields = {
            "authorization",
            "credential",
            "credentials",
            "password",
            "secret",
            "token",
        }

        def assert_no_credentials(value):
            if isinstance(value, dict):
                self.assertFalse(forbidden_fields.intersection(value))
                for child in value.values():
                    assert_no_credentials(child)
            elif isinstance(value, list):
                for child in value:
                    assert_no_credentials(child)

        self.assertEqual(source["mcpServers"]["nx-mcp"], expected_nx)
        self.assertEqual(bundled["mcpServers"]["nx-mcp"], expected_nx)
        self.assertEqual(
            set(source["mcpServers"]),
            {"github", "vercel", "netlify", "postman", "nx-mcp"},
        )
        self.assertEqual(
            set(bundled["mcpServers"]),
            {
                "github",
                "vercel",
                "netlify",
                "postman",
                "nx-mcp",
                "playwright",
                "chrome-devtools",
            },
        )
        assert_no_credentials(source["mcpServers"])
        assert_no_credentials(bundled["mcpServers"])


if __name__ == "__main__":
    unittest.main()
