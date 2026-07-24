from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "verify_agnix_codex_policy.py"


class AgnixCodexPolicyTests(unittest.TestCase):
    def run_verifier(self, diagnostics, metadata=None):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            report = root / "agnix.json"
            report.write_text(
                json.dumps({"diagnostics": diagnostics}), encoding="utf-8"
            )
            if metadata is not None:
                target = root / "skills" / "manual" / "agents" / "openai.yaml"
                target.parent.mkdir(parents=True)
                target.write_text(metadata, encoding="utf-8")
            return subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    str(report),
                    "--repo-root",
                    str(root),
                ],
                check=False,
                capture_output=True,
                text=True,
            )

    def test_accepts_obsolete_agnix_rule_when_official_policy_is_manual_only(self):
        result = self.run_verifier(
            [
                {
                    "level": "error",
                    "rule": "CC-SK-006",
                    "file": "skills/manual/SKILL.md",
                }
            ],
            "policy:\n  allow_implicit_invocation: false\n",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["official_policy_compatibility"], 1)
        self.assertEqual(payload["blocked_errors"], [])

    def test_rejects_obsolete_rule_without_official_policy(self):
        result = self.run_verifier(
            [
                {
                    "level": "error",
                    "rule": "CC-SK-006",
                    "file": "skills/manual/SKILL.md",
                }
            ]
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["status"], "fail")

    def test_rejects_unrelated_agnix_error(self):
        result = self.run_verifier(
            [
                {
                    "level": "error",
                    "rule": "OTHER",
                    "file": "skills/manual/SKILL.md",
                }
            ],
            "policy:\n  allow_implicit_invocation: false\n",
        )
        self.assertEqual(result.returncode, 1)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["blocked_errors"][0]["rule"], "OTHER")


if __name__ == "__main__":
    unittest.main(verbosity=2)
