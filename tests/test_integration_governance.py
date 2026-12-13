"""Static native configuration and installation checks; behavior is tested by the core validator."""
from pathlib import Path
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
INT = ROOT / "integrations"
ROLES = {"architect", "implementer", "business-reviewer", "test-engineer", "documentation-steward", "scout", "decision-partner"}

def claude_config(role):
    top = (INT / "claude-code/agents" / f"{role}.md").read_text().split("---", 2)[1]
    return dict(line.split(": ", 1) for line in top.strip().splitlines())

def codex_config(role):
    return tomllib.loads((INT / "codex/agents" / f"{role}.toml").read_text())

class IntegrationGovernanceTests(unittest.TestCase):
    def test_claude_role_tool_boundaries(self):
        for role in ROLES:
            fm = claude_config(role)
            tools, denied = fm["tools"], fm.get("disallowedTools", "")
            with self.subTest(role=role):
                if role == "architect":
                    self.assertTrue({"Edit", "Write", "Bash"} <= set(tools.split(", ")))
                    self.assertTrue({"Edit", "Write"}.isdisjoint(denied.split(", ")))
                elif role in {"business-reviewer", "scout", "decision-partner"}:
                    self.assertNotIn("Edit", tools.split(", "))
                    self.assertNotIn("Write", tools.split(", "))
                    self.assertTrue({"Edit", "Write"} <= set(denied.split(", ")))
                    self.assertIn("Bash", tools.split(", "))
                if role in {"scout", "decision-partner"}:
                    self.assertEqual(fm["permissionMode"], "plan")
                if role == "scout":
                    self.assertNotIn("Agent(", tools)
                elif role == "test-engineer":
                    self.assertIn("Agent(agad:scout, agad:test-worker)", tools)
                elif role != "architect":
                    self.assertIn("Agent(scout)", tools)
                else:
                    self.assertIn("AskUserQuestion", tools)
                    for worker in ROLES - {"architect"}:
                        self.assertIn(worker, tools)

    def test_codex_sandbox_and_synchronized_agent_definitions(self):
        for role in ROLES:
            mode = "read-only" if role in {"architect", "business-reviewer", "scout", "decision-partner"} else "workspace-write"
            self.assertEqual(codex_config(role)["sandbox_mode"], mode)
            self.assertEqual((INT / "codex/agents" / f"{role}.toml").read_bytes(),
                             (INT / "codex/.codex/agents" / f"{role}.toml").read_bytes())

    def test_entrypoints_and_canonical_role_files_exist(self):
        for base, role, entry in (
            ("claude-code", "agents/architect.md", "templates/CLAUDE.md"),
            ("codex", "agents/architect.toml", "AGENTS.md"),
        ):
            for file in (role, entry, "skills/agad/SKILL.md"):
                self.assertTrue((INT / base / file).is_file())
                self.assertTrue((INT / base / file).read_text().strip())

if __name__ == "__main__":
    unittest.main()
