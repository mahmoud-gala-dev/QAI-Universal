"""Static/installation checks only; native live acceptance is separate."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ("qa-openspec-audit", "qa-openspec-remediate", "qa-architecture-guard", "qa-openspec-archive")

class OpenSpecSkillContract(unittest.TestCase):
    def test_installs_four_skills_and_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run([sys.executable, str(ROOT / "install.py"), "--project", tmp, "--no-deps"], check=True, capture_output=True)
            for host in (".claude/skills", ".agents/skills", ".agent/skills", ".cursor/skills"):
                for name in SKILLS:
                    src = ROOT / "skills" / name / "SKILL.md"
                    dst = root / host / name / "SKILL.md"
                    self.assertEqual(src.read_bytes(), dst.read_bytes())
            self.assertTrue((root / ".qa-intelligence/references/OPENSPEC-CLOSED-LOOP.md").is_file())
            self.assertEqual(json.loads((root / ".qa-intelligence/installed.json").read_text())["version"], "0.6.0-rc.1")
    def test_orchestrator_routes_both_phases(self):
        content = (ROOT / "skills/qa-orchestrator/SKILL.md").read_text(encoding="utf-8")
        for name in SKILLS:
            self.assertIn(name, content)
        self.assertIn("FIRST_AUDIT", content)
        self.assertIn("SECOND_AUDIT", content)
    def test_archive_contract_has_required_guards(self):
        s = (ROOT / "skills/qa-openspec-archive/SKILL.md").read_text(encoding="utf-8")
        for phrase in ("final application build", "strict validation", "Fixed verified", "architecture guard passes", "never fabricate archive"):
            self.assertIn(phrase, s)
