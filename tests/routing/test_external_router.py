#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from select_external_specialist import approval_binding
from skill_router import RoutingError, compile_route, external_route


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class ExternalRouterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.vibe_root = Path(self.temporary.name) / "vibe"
        body = self.vibe_root / "bundled/skills/demo/SKILL.md"
        body.parent.mkdir(parents=True)
        body.write_text("# Demo\n\nGoverned external specialist.\n", encoding="utf-8")
        subprocess.run(["git", "init", "-q", str(self.vibe_root)], check=True)
        subprocess.run(
            ["git", "-C", str(self.vibe_root), "config", "user.name", "Test"],
            check=True,
        )
        subprocess.run(
            [
                "git",
                "-C",
                str(self.vibe_root),
                "config",
                "user.email",
                "test@example.com",
            ],
            check=True,
        )
        subprocess.run(
            ["git", "-C", str(self.vibe_root), "add", "-f", "."],
            check=True,
        )
        subprocess.run(
            ["git", "-C", str(self.vibe_root), "commit", "-qm", "fixture"],
            check=True,
        )
        self.source_commit = subprocess.check_output(
            ["git", "-C", str(self.vibe_root), "rev-parse", "HEAD"],
            text=True,
        ).strip()
        body_sha = digest(body.read_bytes())
        self.record = {
            "id": "vibe:demo",
            "skill_id": "demo",
            "name": "Demo",
            "description": "Governed external specialist",
            "status": "eligible",
            "alias_target": None,
            "classification": {"risk_score": 1, "categories": ["testing"]},
            "source": {
                "repository": "example/vibe",
                "commit": self.source_commit,
                "path": "bundled/skills/demo/SKILL.md",
                "sha256": body_sha,
            },
            "body_loading": {
                "path": "bundled/skills/demo/SKILL.md",
                "expected_sha256": body_sha,
            },
        }
        self.registry = {
            "schema_version": 1,
            "registry_id": "fixture",
            "source_repository": "example/vibe",
            "source_commit": self.source_commit,
            "records": [self.record],
        }
        self.policy = {
            "schema_version": 1,
            "policy_id": "fixture-policy",
            "source_repository": "example/vibe",
            "source_commit": self.source_commit,
        }
        self.core_route = compile_route(
            candidates=[],
            mode="full",
            profile="engineering",
            stage="implementation",
        )

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def call(self, *, approval=None, core_route=None, body_output=None):
        return external_route(
            core_route=core_route or self.core_route,
            registry=self.registry,
            policy=self.policy,
            query="Demo specialist",
            select_id="vibe:demo",
            approval=approval,
            vibe_root=self.vibe_root,
            body_output=body_output,
            max_results=5,
        )

    def approved_contract(self):
        binding = approval_binding(
            registry=self.registry,
            policy=self.policy,
            core_route_sha256=self.core_route["route_sha256"],
            query="Demo specialist",
            record=self.record,
        )
        return {
            "schema_version": 1,
            "approval_id": "approval-fixture",
            "state": "approved",
            "binding": binding,
        }

    def test_external_selection_requires_version_bound_approval(self) -> None:
        result = self.call()
        self.assertEqual("denied", result["decision"])
        self.assertEqual(
            ["external_explicit_approval_required"],
            result["reason_codes"],
        )
        self.assertEqual(
            self.core_route["route_sha256"],
            result["approval_binding"]["core_route_sha256"],
        )

    def test_approved_contract_loads_only_the_selected_body(self) -> None:
        output = Path(self.temporary.name) / "selected.md"
        result = self.call(
            approval=self.approved_contract(),
            body_output=output,
        )
        self.assertEqual("selected", result["decision"], result)
        self.assertEqual("approved", result["approval_state"])
        self.assertTrue(result["source_verified"])
        self.assertTrue(result["body_loaded"])
        self.assertEqual(
            self.record["source"]["sha256"],
            digest(output.read_bytes()),
        )

    def test_revoked_contract_is_denied(self) -> None:
        approval = self.approved_contract()
        approval["state"] = "revoked"
        result = self.call(approval=approval)
        self.assertEqual(
            ["external_approval_not_active"],
            result["reason_codes"],
        )

    def test_stale_binding_is_denied(self) -> None:
        approval = self.approved_contract()
        approval["binding"]["policy_sha256"] = "0" * 64
        result = self.call(approval=approval)
        self.assertEqual(
            ["external_approval_binding_mismatch"],
            result["reason_codes"],
        )

    def test_tampered_core_route_fails_closed_before_external_discovery(self) -> None:
        core_route = deepcopy(self.core_route)
        core_route["ordered_skills"].append("not-a-real-skill")
        with self.assertRaisesRegex(RoutingError, "invalid core route"):
            self.call(core_route=core_route)


if __name__ == "__main__":
    unittest.main(verbosity=2)
