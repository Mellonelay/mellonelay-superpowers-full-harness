#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from skill_router import (  # noqa: E402
    GRAPH_PATH,
    RoutingError,
    compile_route,
    load_inputs,
    suggest_candidates,
    validate_graph,
    validate_route,
)


class SkillRouterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.catalog, self.graph = load_inputs()

    def test_graph_covers_exactly_all_62_skills(self) -> None:
        self.assertEqual([], validate_graph(self.catalog, self.graph))
        self.assertEqual(62, len(self.catalog))
        self.assertEqual(62, len(self.graph["nodes"]))
        self.assertEqual(
            {entry["id"] for entry in self.catalog},
            set(self.graph["nodes"]),
        )

    def test_minimal_route_uses_only_entry_chain(self) -> None:
        route = compile_route(candidates=[], mode="minimal", profile="minimal", stage="discovery")
        self.assertEqual(self.graph["entry_chain"], route["ordered_skills"])
        self.assertEqual(59, len(route["excluded_skills"]))

    def test_full_read_completion_expands_required_proof_chain(self) -> None:
        route = compile_route(
            candidates=["full-read-audit"],
            mode="full",
            profile="engineering",
            stage="completion",
            request="Read every file and prove it.",
        )
        ordered = route["ordered_skills"]
        for required in (
            "using-superpowers",
            "kernel-using-full-harness",
            "kernel-intent-contract",
            "kernel-capability-router",
            "instruction-integrity",
            "kernel-evidence-memory",
            "graphify-graphify-first",
            "full-read-audit",
            "verification-before-completion",
            "claim-verification",
            "quorum-quorum-review",
        ):
            self.assertIn(required, ordered)
        self.assertLess(ordered.index("instruction-integrity"), ordered.index("full-read-audit"))
        self.assertLess(ordered.index("full-read-audit"), ordered.index("claim-verification"))
        self.assertLess(ordered.index("claim-verification"), ordered.index("quorum-quorum-review"))
        self.assertLess(len(ordered), 62)

    def test_authentication_bug_route_expands_debug_security_and_tdd_gates(self) -> None:
        route = compile_route(
            candidates=["systematic-debugging", "addy-security-and-hardening"],
            mode="iteration",
            profile="engineering",
            stage="completion",
        )
        ordered = route["ordered_skills"]
        for required in (
            "systematic-debugging",
            "addy-source-driven-development",
            "addy-security-and-hardening",
            "test-driven-development",
            "verification-before-completion",
            "claim-verification",
        ):
            self.assertIn(required, ordered)

    def test_backend_service_route_expands_design_and_delivery_gates(self) -> None:
        route = compile_route(
            candidates=["tech-backend-service-design"],
            mode="full",
            profile="engineering",
            stage="completion",
            request="Build a production backend service with transactions and idempotency.",
        )
        ordered = route["ordered_skills"]
        for required in (
            "brainstorming",
            "graphify-graphify-first",
            "dexi-system-design",
            "matt-domain-modeling",
            "matt-codebase-design",
            "addy-api-and-interface-design",
            "addy-source-driven-development",
            "test-driven-development",
            "tech-backend-service-design",
            "addy-security-and-hardening",
            "addy-observability-and-instrumentation",
            "requesting-code-review",
            "verification-before-completion",
            "claim-verification",
        ):
            self.assertIn(required, ordered)
        self.assertLess(ordered.index("matt-domain-modeling"), ordered.index("tech-backend-service-design"))
        self.assertLess(ordered.index("addy-api-and-interface-design"), ordered.index("tech-backend-service-design"))
        self.assertLess(ordered.index("test-driven-development"), ordered.index("tech-backend-service-design"))
        self.assertLess(ordered.index("tech-backend-service-design"), ordered.index("addy-security-and-hardening"))
        self.assertLess(ordered.index("tech-backend-service-design"), ordered.index("requesting-code-review"))

    def test_fast_desktop_request_discovers_fast_execution_skill(self) -> None:
        suggestions = suggest_candidates(
            "Use Desktop Commander to implement this repository task quickly with a persistent shell and bounded VM workflow.",
            self.catalog,
            self.graph,
            "engineering",
        )
        self.assertGreater(len(suggestions), 0)
        self.assertEqual("mellonelay-fast-desktop-execution", suggestions[0]["id"])
        self.assertIn("desktop commander repository work", suggestions[0]["matched_triggers"])

    def test_free_form_request_shorthand_returns_suggestions(self) -> None:
        command = [
            sys.executable,
            str(ROOT / "scripts" / "skill_router.py"),
            "Second Brain MCP connection check",
        ]
        payload = json.loads(subprocess.check_output(command, text=True))
        self.assertEqual("natural-language-shorthand", payload["invocation"])
        self.assertEqual("second-brain-orchestration", payload["suggestions"][0]["id"])

    def test_unknown_single_token_remains_an_invalid_subcommand(self) -> None:
        command = [sys.executable, str(ROOT / "scripts" / "skill_router.py"), "compiel"]
        completed = subprocess.run(command, text=True, capture_output=True, check=False)
        self.assertEqual(2, completed.returncode)
        self.assertIn("invalid choice", completed.stderr)

    def test_manual_only_skill_requires_explicit_approval(self) -> None:
        with self.assertRaisesRegex(RoutingError, "manual-only skill lacks explicit approval"):
            compile_route(
                candidates=["security-lab-hack-agent-systems"],
                mode="full",
                profile="security",
                stage="implementation",
            )

    def test_manual_only_skill_requires_compatible_profile(self) -> None:
        with self.assertRaisesRegex(RoutingError, "not available in profile engineering"):
            compile_route(
                candidates=["security-lab-hack-agent-systems"],
                mode="full",
                profile="engineering",
                stage="implementation",
                approved_manual={"security-lab-hack-agent-systems"},
            )

    def test_manual_only_skill_compiles_when_approved(self) -> None:
        route = compile_route(
            candidates=["security-lab-hack-agent-systems"],
            mode="full",
            profile="security",
            stage="completion",
            approved_manual={"security-lab-hack-agent-systems"},
        )
        self.assertIn("security-lab-hack-agent-systems", route["ordered_skills"])
        self.assertIn("addy-security-and-hardening", route["ordered_skills"])
        self.assertIn("quorum-quorum-review", route["ordered_skills"])

    def test_route_is_stable_across_python_hash_seeds(self) -> None:
        command = [
            sys.executable,
            str(ROOT / "scripts" / "skill_router.py"),
            "compile",
            "--mode", "full",
            "--profile", "full",
            "--stage", "implementation",
            "--candidate", "agent-behavior-observatory",
            "--candidate", "drift-detection",
            "--candidate", "addy-source-driven-development",
        ]
        outputs = []
        for seed in ("1", "2", "99"):
            environment = os.environ.copy()
            environment["PYTHONHASHSEED"] = seed
            outputs.append(subprocess.check_output(command, text=True, env=environment))
        self.assertEqual(outputs[0], outputs[1])
        self.assertEqual(outputs[0], outputs[2])

    def test_route_is_stable_across_python_hash_seeds(self) -> None:
        command = [
            sys.executable,
            str(ROOT / "scripts" / "skill_router.py"),
            "compile",
            "--mode", "full",
            "--profile", "full",
            "--stage", "implementation",
            "--candidate", "agent-behavior-observatory",
            "--candidate", "drift-detection",
            "--candidate", "addy-source-driven-development",
        ]
        outputs = []
        for seed in ("1", "2", "99"):
            environment = os.environ.copy()
            environment["PYTHONHASHSEED"] = seed
            outputs.append(subprocess.check_output(command, text=True, env=environment))
        self.assertEqual(outputs[0], outputs[1])
        self.assertEqual(outputs[0], outputs[2])

    def test_route_digest_detects_tampering(self) -> None:
        route = compile_route(
            candidates=["brainstorming", "writing-plans"],
            mode="full",
            profile="engineering",
            stage="implementation",
        )
        self.assertEqual([], validate_route(route))
        route["ordered_skills"].append("lifeos-world-threat-model")
        self.assertIn(
            "route field does not match current graph: ordered_skills",
            validate_route(route),
        )

    def test_lexical_suggestion_checks_catalog_metadata(self) -> None:
        suggestions = suggest_candidates(
            "Fix this authentication bug and failing test",
            self.catalog,
            self.graph,
            "engineering",
        )
        suggested = {item["id"] for item in suggestions}
        self.assertIn("systematic-debugging", suggested)
        self.assertIn("addy-security-and-hardening", suggested)

    def test_backend_build_request_discovers_backend_service_skill(self) -> None:
        suggestions = suggest_candidates(
            "Build a production NestJS backend service with transactions, idempotency, concurrency, authorization, and observability.",
            self.catalog,
            self.graph,
            "engineering",
        )
        self.assertGreater(len(suggestions), 0)
        self.assertEqual("tech-backend-service-design", suggestions[0]["id"])
        self.assertIn("backend service", suggestions[0]["matched_triggers"])
        self.assertIn("idempotency", suggestions[0]["matched_triggers"])
        self.assertIn("concurrency", suggestions[0]["matched_triggers"])

    def test_requires_cycle_is_rejected(self) -> None:
        broken = deepcopy(self.graph)
        broken["nodes"]["using-superpowers"]["requires"] = ["kernel-capability-router"]
        errors = validate_graph(self.catalog, broken)
        self.assertTrue(any(error.startswith("requires cycle:") for error in errors))


if __name__ == "__main__":
    unittest.main(verbosity=2)
