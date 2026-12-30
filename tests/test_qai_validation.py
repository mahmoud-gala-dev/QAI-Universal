"""Unit tests for the qai_validation self-validation runner."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]


class QaiValidationRunnerTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-m", "qai_validation", *args],
            cwd=BASE, capture_output=True, text=True, timeout=60,
        )

    def test_doctor_reports_environment(self):
        p = self.run_cli("doctor")
        self.assertEqual(p.returncode, 0, p.stderr)
        data = json.loads(p.stdout)
        self.assertEqual(data["status"], "PASS")
        self.assertIn("python", data["tools"])
        self.assertIn("playwright", data["python_packages"])

    def test_validate_strict_passes(self):
        p = self.run_cli("validate", "--strict")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        data = json.loads(p.stdout)
        self.assertTrue(data["ok"])
        self.assertEqual(data["unreachable_skills"], [])

    def test_benchmark_catalog_integrity(self):
        p = self.run_cli("benchmark", "--skill", "qa-evidence-verifier")
        self.assertEqual(p.returncode, 0, p.stderr)
        data = json.loads(p.stdout)
        self.assertGreaterEqual(data["behavioral_evals_defined"], 1)

    def test_integration_offline_mode(self):
        p = self.run_cli("integration", "--offline")
        self.assertEqual(p.returncode, 0, p.stderr)
        data = json.loads(p.stdout)
        self.assertEqual(data["status"], "PASS")
        statuses = {c["id"]: c["status"] for c in data["checks"]}
        self.assertEqual(statuses["INT-INSTALL-NO-DEPS"], "PASS")


if __name__ == "__main__":
    unittest.main()
