from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable

from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import SchemaError, ValidationError
from referencing import Registry, Resource
from referencing.exceptions import Unresolvable
from referencing.jsonschema import DRAFT202012

from .common import ContractError, load_json


_SCHEMA_MAP_KEYWORDS = {
    "$defs",
    "dependentSchemas",
    "patternProperties",
    "properties",
}
_SCHEMA_ARRAY_KEYWORDS = {
    "allOf",
    "anyOf",
    "oneOf",
    "prefixItems",
}
_SCHEMA_SINGLE_KEYWORDS = {
    "additionalItems",
    "additionalProperties",
    "contains",
    "else",
    "if",
    "items",
    "not",
    "propertyNames",
    "then",
    "unevaluatedItems",
    "unevaluatedProperties",
}
_ANNOTATION_KEYWORDS = {
    "$comment",
    "$id",
    "$schema",
    "$vocabulary",
    "contentEncoding",
    "contentMediaType",
    "contentSchema",
    "default",
    "deprecated",
    "description",
    "examples",
    "readOnly",
    "title",
    "writeOnly",
}
_CORE_KEYWORDS = {
    "$anchor",
    "$dynamicAnchor",
    "$dynamicRef",
    "$ref",
}
_SUPPORTED_KEYWORDS = (
    set(Draft202012Validator.VALIDATORS)
    | _ANNOTATION_KEYWORDS
    | _CORE_KEYWORDS
    | _SCHEMA_MAP_KEYWORDS
    | _SCHEMA_ARRAY_KEYWORDS
    | _SCHEMA_SINGLE_KEYWORDS
)


class SchemaRegistry:
    """Local-only JSON Schema Draft 2020-12 registry for Observatory contracts."""

    def __init__(self, schema_root: Path | str | None = None):
        root = Path(schema_root) if schema_root else Path(__file__).resolve().parents[2] / "schemas"
        self.schema_root = root.resolve()
        self._cache: dict[str, dict[str, Any]] = {}
        self._registry = self._build_registry()

    def _schema_path(self, schema_name: str) -> Path:
        candidate = Path(schema_name)
        if candidate.name != schema_name or candidate.suffix != ".json":
            raise ContractError(f"schema reference must be a sibling JSON filename: {schema_name}")
        schema_path = (self.schema_root / candidate).resolve()
        if schema_path.parent != self.schema_root:
            raise ContractError(f"schema reference escapes schema root: {schema_name}")
        return schema_path

    def _load_schema(self, schema_name: str) -> dict[str, Any]:
        schema_path = self._schema_path(schema_name)
        if schema_name not in self._cache:
            schema = load_json(schema_path)
            if not isinstance(schema, dict):
                raise ContractError(f"schema is not an object: {schema_path}")
            self._assert_supported_keywords(schema, path=f"schema:{schema_name}")
            try:
                Draft202012Validator.check_schema(schema)
            except SchemaError as exc:
                raise ContractError(f"invalid Draft 2020-12 schema {schema_name}: {exc.message}") from exc
            self._cache[schema_name] = schema
        return self._cache[schema_name]

    def _build_registry(self) -> Registry:
        if not self.schema_root.is_dir():
            raise ContractError(f"schema root does not exist: {self.schema_root}")
        resources: list[tuple[str, Resource[Any]]] = []
        for schema_path in sorted(self.schema_root.glob("*.json")):
            schema = self._load_schema(schema_path.name)
            resource = Resource.from_contents(schema, default_specification=DRAFT202012)
            resources.append((schema_path.as_uri(), resource))
            schema_id = schema.get("$id")
            if isinstance(schema_id, str) and schema_id:
                resources.append((schema_id, resource))
        return Registry().with_resources(resources)

    def _assert_supported_keywords(self, schema: Any, *, path: str) -> None:
        if isinstance(schema, bool):
            return
        if not isinstance(schema, dict):
            raise ContractError(f"{path}: schema node must be an object or boolean")
        unknown = sorted(set(schema) - _SUPPORTED_KEYWORDS)
        if unknown:
            raise ContractError(f"{path}: unsupported schema keyword(s): {', '.join(unknown)}")
        for keyword in _SCHEMA_MAP_KEYWORDS:
            value = schema.get(keyword)
            if value is None:
                continue
            if not isinstance(value, dict):
                raise ContractError(f"{path}.{keyword}: expected object")
            for name, child in value.items():
                self._assert_supported_keywords(child, path=f"{path}.{keyword}.{name}")
        for keyword in _SCHEMA_ARRAY_KEYWORDS:
            value = schema.get(keyword)
            if value is None:
                continue
            if not isinstance(value, list):
                raise ContractError(f"{path}.{keyword}: expected array")
            for index, child in enumerate(value):
                self._assert_supported_keywords(child, path=f"{path}.{keyword}[{index}]")
        for keyword in _SCHEMA_SINGLE_KEYWORDS:
            if keyword in schema:
                self._assert_supported_keywords(schema[keyword], path=f"{path}.{keyword}")

    @staticmethod
    def _error_key(error: ValidationError) -> tuple[str, str]:
        path = "$" + "".join(
            f"[{part}]" if isinstance(part, int) else f".{part}"
            for part in error.absolute_path
        )
        return path, error.message

    @staticmethod
    def _format_errors(errors: Iterable[ValidationError]) -> str:
        formatted = []
        for error in sorted(errors, key=SchemaRegistry._error_key):
            path, _ = SchemaRegistry._error_key(error)
            formatted.append(f"{path}: {error.message}")
        return "; ".join(formatted)

    def validate(self, schema_name: str, value: Any) -> None:
        schema = self._load_schema(schema_name)
        try:
            validator = Draft202012Validator(
                schema,
                registry=self._registry,
                format_checker=FormatChecker(),
            )
            errors = list(validator.iter_errors(value))
        except (Unresolvable, SchemaError) as exc:
            raise ContractError(f"{schema_name} validation infrastructure failed: {exc}") from exc
        if errors:
            raise ContractError(
                f"{schema_name} validation failed: {self._format_errors(errors)}"
            )
