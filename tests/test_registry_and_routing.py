"""Automated validation for skills-registry.json, routing reachability, and SDO structure."""
import json
import sys
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))

from qai_validation.registry import REGISTRY_PATH, build_registry, validate_repo


class RegistryAndRoutingTests(unittest.TestCase):
    def test_registry_is_fresh_and_complete(self):
        self.assertTrue(REGISTRY_PATH.is_file(), "kit/skills-registry.json must exist")
        on_disk = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
        fresh = build_registry(write=False)
        self.assertEqual(on_disk["skills_count"], 46)
        self.assertEqual(on_disk["skills"], fresh["skills"], "Run python -m qai_validation inventory to refresh registry")

    def test_zero_errors_warnings_and_unreachable_skills(self):
        res = validate_repo()
        self.assertTrue(res["ok"], f"Validation errors: {res['errors']}")
        self.assertEqual(res["unreachable_skills"], [], f"Unreachable skills: {res['unreachable_skills']}")
        self.assertEqual(res["warnings"], [], f"Style warnings: {res['warnings']}")

    def test_all_46_skills_have_use_when_headings_checklists_guardrails(self):
        reg = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
        for skill in reg["skills"]:
            with self.subTest(skill=skill["name"]):
                text = (BASE / skill["path"]).read_text(encoding="utf-8")
                self.assertTrue(skill["description"].startswith("Use when"))
                self.assertIn("## ", text)
                self.assertIn("- [ ]", text)
                self.assertGreaterEqual(len(skill["compatible_hosts"]), 4)


if __name__ == "__main__":
    unittest.main()
