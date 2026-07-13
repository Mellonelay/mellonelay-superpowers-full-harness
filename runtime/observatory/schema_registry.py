from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .common import ContractError, load_json


class SchemaRegistry:
    """Narrow Draft 2020-12 validator for shipped Observatory contracts."""

    def __init__(self, schema_root: Path | str | None = None):
        root = Path(schema_root) if schema_root else Path(__file__).resolve().parents[2] / "schemas"
        self.schema_root = root.resolve()
        self._cache: dict[str, dict[str, Any]] = {}

    def _load_schema(self, schema_name: str) -> dict[str, Any]:
        candidate = Path(schema_name)
        if candidate.name != schema_name or candidate.suffix != ".json":
            raise ContractError(f"schema reference must be a sibling JSON filename: {schema_name}")
        schema_path = (self.schema_root / candidate).resolve()
        if schema_path.parent != self.schema_root:
            raise ContractError(f"schema reference escapes schema root: {schema_name}")
        if schema_name not in self._cache:
            schema = load_json(schema_path)
            if not isinstance(schema, dict):
                raise ContractError(f"schema is not an object: {schema_path}")
            self._cache[schema_name] = schema
        return self._cache[schema_name]

    def validate(self, schema_name: str, value: Any) -> None:
        schema = self._load_schema(schema_name)
        errors = self._validate(schema, value, root=schema, path="$")
        if errors:
            raise ContractError(f"{schema_name} validation failed: {'; '.join(errors)}")

    def _resolve_ref(
        self,
        root: dict[str, Any],
        reference: str,
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        target_root = root
        fragment = reference
        if not reference.startswith("#"):
            schema_name, separator, suffix = reference.partition("#")
            target_root = self._load_schema(schema_name)
            fragment = f"#{suffix}" if separator else "#"
        if fragment == "#":
            return target_root, target_root
        if not fragment.startswith("#/"):
            raise ContractError(f"unsupported schema reference: {reference}")
        value: Any = target_root
        for part in fragment[2:].split("/"):
            key = part.replace("~1", "/").replace("~0", "~")
            try:
                value = value[key]
            except (KeyError, TypeError) as exc:
                raise ContractError(f"unresolvable schema reference: {reference}") from exc
        if not isinstance(value, dict):
            raise ContractError(f"schema reference does not resolve to an object: {reference}")
        return value, target_root

    def _validate(
        self,
        schema: dict[str, Any],
        value: Any,
        *,
        root: dict[str, Any],
        path: str,
    ) -> list[str]:
        if "$ref" in schema:
            resolved, resolved_root = self._resolve_ref(root, schema["$ref"])
            return self._validate(resolved, value, root=resolved_root, path=path)
        errors: list[str] = []
        declared_types = schema.get("type")
        if declared_types:
            allowed = [declared_types] if isinstance(declared_types, str) else declared_types
            checks = {
                "object": isinstance(value, dict),
                "array": isinstance(value, list),
                "string": isinstance(value, str),
                "boolean": isinstance(value, bool),
                "integer": isinstance(value, int) and not isinstance(value, bool),
                "number": isinstance(value, (int, float)) and not isinstance(value, bool),
                "null": value is None,
            }
            if not any(checks.get(item, False) for item in allowed):
                return [f"{path}: expected {allowed}"]
        if "const" in schema and value != schema["const"]:
            errors.append(f"{path}: const mismatch")
        if "enum" in schema and value not in schema["enum"]:
            errors.append(f"{path}: enum mismatch")
        if isinstance(value, str):
            if len(value) < schema.get("minLength", 0):
                errors.append(f"{path}: shorter than minLength")
            if "pattern" in schema and re.search(schema["pattern"], value) is None:
                errors.append(f"{path}: pattern mismatch")
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            if "minimum" in schema and value < schema["minimum"]:
                errors.append(f"{path}: below minimum")
            if "maximum" in schema and value > schema["maximum"]:
                errors.append(f"{path}: above maximum")
        if isinstance(value, list):
            if len(value) < schema.get("minItems", 0):
                errors.append(f"{path}: fewer than minItems")
            if "maxItems" in schema and len(value) > schema["maxItems"]:
                errors.append(f"{path}: more than maxItems")
            if schema.get("uniqueItems"):
                encoded = [json.dumps(item, sort_keys=True, ensure_ascii=False) for item in value]
                if len(encoded) != len(set(encoded)):
                    errors.append(f"{path}: duplicate array items")
            for index, item in enumerate(value):
                errors.extend(self._validate(schema.get("items", {}), item, root=root, path=f"{path}[{index}]"))
        if isinstance(value, dict):
            for key in schema.get("required", []):
                if key not in value:
                    errors.append(f"{path}: missing {key}")
            properties = schema.get("properties", {})
            if schema.get("additionalProperties") is False:
                for key in value:
                    if key not in properties:
                        errors.append(f"{path}: unexpected {key}")
            for key, item in value.items():
                if key in properties:
                    errors.extend(self._validate(properties[key], item, root=root, path=f"{path}.{key}"))
        for branch in schema.get("allOf", []):
            condition = branch.get("if")
            condition_matches = condition is None or not self._validate(condition, value, root=root, path=path)
            if condition_matches:
                errors.extend(self._validate(branch.get("then", branch), value, root=root, path=path))
        return errors
