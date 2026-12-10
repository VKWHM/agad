"""Native execution settings, not particular words in prompts."""
from pathlib import Path
import tomllib
import unittest

INT = Path(__file__).resolve().parents[1] / "integrations"

class ExecutionAutonomyTests(unittest.TestCase):
    def test_codex_nested_roles_available(self):
        config = tomllib.loads((INT / "codex/.codex/config.toml").read_text())
        self.assertTrue(config["features"]["multi_agent"])

    def test_all_harnesses_ship_primary_roles(self):
        for role in ("architect", "implementer", "business-reviewer", "test-engineer"):
            for harness in ("codex", "claude-code", "antigravity", "oh-my-pi"):
                name = ("agad-" if harness == "antigravity" else "") + role
                ext = ".toml" if harness == "codex" else ".md"
                with self.subTest(harness=harness, role=role):
                    self.assertTrue((INT / harness / "agents" / (name + ext)).is_file())
