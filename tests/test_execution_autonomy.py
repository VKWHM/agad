"""Check autonomy guidance is present at every harness's actual role entry points."""
import pathlib
import tomllib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
INT = ROOT / "integrations"

def prompt(harness, role):
    if harness == "codex":
        return tomllib.loads((INT / harness / "agents" / (role + ".toml")).read_text())["developer_instructions"]
    name = ("agad-" if harness == "antigravity" else "") + role + ".md"
    return (INT / harness / "agents" / name).read_text()

class ExecutionAutonomyTests(unittest.TestCase):
    def test_all_harnesses_preserve_authority_and_allow_execution_choices(self):
        for harness in ("codex", "claude-code", "antigravity", "oh-my-pi"):
            with self.subTest(harness=harness):
                architect = prompt(harness, "architect").lower()
                implementer = prompt(harness, "implementer").lower()
                self.assertIn("compaction", architect)
                self.assertIn("routine execution choices need no developer approval", architect)
                self.assertIn("provisional", architect)
                self.assertIn("compaction", implementer)
                self.assertIn("approved", implementer)
                self.assertIn("invariant", implementer)
                self.assertNotIn("before editing, trace", implementer)
                self.assertNotIn("before editing, inspect", implementer)
                self.assertNotIn("prefer: no change", implementer)
                reviewer = prompt(harness, "business-reviewer").lower()
                self.assertIn("scenario-first independence", reviewer)
                self.assertIn("candidate binding", reviewer)
                tester = prompt(harness, "test-engineer").lower()
                self.assertIn("routine execution choices", tester)
                self.assertIn("approved", tester)

    def test_omp_context_refresh_is_not_a_human_gate(self):
        architect = prompt("oh-my-pi", "architect")
        self.assertIn("refreshing context does not authorize new work", architect)
        self.assertNotIn("ONLY when you and the Developer decide", architect)
        self.assertNotIn('"compaction.enabled": false', (INT / "oh-my-pi/src/sessions.ts").read_text())

if __name__ == "__main__":
    unittest.main()
