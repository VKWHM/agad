"""Check synchronized native Implementer configuration."""
from pathlib import Path
import unittest
import tomllib

ROOT = Path(__file__).resolve().parents[1]
CODEX = ROOT / "integrations/codex/agents/implementer.toml"
COPY = ROOT / "integrations/codex/.codex/agents/implementer.toml"

class ImplementerGuidanceTests(unittest.TestCase):
    def test_codex_copies_match(self):
        self.assertEqual(CODEX.read_bytes(), COPY.read_bytes())
        self.assertEqual(tomllib.loads(CODEX.read_text())["sandbox_mode"], "workspace-write")
