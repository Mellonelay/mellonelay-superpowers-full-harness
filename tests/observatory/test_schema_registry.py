#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.observatory.common import ContractError
from runtime.observatory.schema_registry import SchemaRegistry


def write_schema(root: Path, name: str, value: dict) -> None:
    (root / name).write_text(json.dumps(value, indent=2) + "\n")


def expect_rejected(registry: SchemaRegistry, schema: str, value: object, text: str = "") -> None:
    try:
        registry.validate(schema, value)
    except ContractError as exc:
        if text:
            assert text in str(exc), str(exc)
    else:
        raise AssertionError(f"{schema} unexpectedly accepted {value!r}")


def test_shipped_anyof_rejects_invalid_previous_hash() -> None:
    registry = SchemaRegistry()
    observation = {
        "observation_id": "a" * 64,
        "action_id": "action-1",
        "host": "test-host",
        "mode": "observe_only",
        "request_id": "request-1",
        "mission_id": "mission-1",
        "predicted_outcome": "blocked",
        "reason_codes": ["approval_required"],
        "matched_approval_id": None,
        "enforcement_applied": False,
        "execution_performed": False,
        "observed_at": "2026-07-14T00:00:00+00:00",
        "previous_hash": 12345,
        "record_hash": "b" * 64,
    }
    expect_rejected(registry, "host-observation.schema.json", observation, "previous_hash")


def test_composition_and_nested_reference() -> None:
    with tempfile.TemporaryDirectory(prefix="schema-registry-") as tmp:
        root = Path(tmp)
        write_schema(root, "child.schema.json", {
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            "$id": "https://mellonelay.dev/test/child.schema.json",
            "type": "object",
            "required": ["kind", "value"],
            "properties": {
                "kind": {"const": "child"},
                "value": {"type": "string", "pattern": "^[A-Z]+$"},
            },
            "additionalProperties": False,
        })
        write_schema(root, "root.schema.json", {
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            "$id": "https://mellonelay.dev/test/root.schema.json",
            "allOf": [
                {"$ref": "child.schema.json"},
                {
                    "if": {"properties": {"kind": {"const": "child"}}, "required": ["kind"]},
                    "then": {"properties": {"value": {"minLength": 2}}},
                    "else": {"not": {}},
                },
            ],
        })
        write_schema(root, "union.schema.json", {
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            "$id": "https://mellonelay.dev/test/union.schema.json",
            "anyOf": [{"const": "A"}, {"const": "B"}],
        })
        write_schema(root, "exclusive.schema.json", {
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            "$id": "https://mellonelay.dev/test/exclusive.schema.json",
            "oneOf": [{"type": "number"}, {"type": "integer"}],
        })
        registry = SchemaRegistry(root)
        registry.validate("root.schema.json", {"kind": "child", "value": "OK"})
        registry.validate("union.schema.json", "A")
        expect_rejected(registry, "root.schema.json", {"kind": "child", "value": "x"})
        expect_rejected(registry, "root.schema.json", {"kind": "child", "value": "12"})
        expect_rejected(registry, "union.schema.json", "C")
        expect_rejected(registry, "exclusive.schema.json", 3)


def test_unknown_keyword_and_unregistered_remote_ref_fail_closed() -> None:
    with tempfile.TemporaryDirectory(prefix="schema-registry-unknown-") as tmp:
        root = Path(tmp)
        write_schema(root, "unknown.schema.json", {
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            "$id": "https://mellonelay.dev/test/unknown.schema.json",
            "type": "string",
            "madeUpConstraint": True,
        })
        try:
            SchemaRegistry(root)
        except ContractError as exc:
            assert "unsupported schema keyword" in str(exc)
        else:
            raise AssertionError("unknown schema keyword must fail closed")

    with tempfile.TemporaryDirectory(prefix="schema-registry-remote-") as tmp:
        root = Path(tmp)
        write_schema(root, "remote.schema.json", {
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            "$id": "https://mellonelay.dev/test/remote.schema.json",
            "$ref": "https://example.invalid/not-registered.schema.json",
        })
        registry = SchemaRegistry(root)
        expect_rejected(registry, "remote.schema.json", {}, "validation infrastructure failed")


def main() -> None:
    test_shipped_anyof_rejects_invalid_previous_hash()
    test_composition_and_nested_reference()
    test_unknown_keyword_and_unregistered_remote_ref_fail_closed()
    print("DRAFT202012_SCHEMA_REGISTRY_PASS")


if __name__ == "__main__":
    main()
