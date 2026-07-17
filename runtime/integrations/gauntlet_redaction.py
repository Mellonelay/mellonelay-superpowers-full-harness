from __future__ import annotations

import json
import math
import os
import re
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Callable, Iterable

from runtime.observatory.common import ContractError, canonical_json, digest_json, load_json
from runtime.observatory.schema_registry import SchemaRegistry


_SCHEMA_NAME = "gauntlet-redaction-policy.schema.json"
_JSON_SCALARS = (str, int, float, bool, type(None))
ProgressObserver = Callable[[str, dict[str, Any]], None]
EventObserver = Callable[[dict[str, Any]], None]


def _normalize_key(key: str) -> str:
    return re.sub(r"[^a-z0-9]", "", key.casefold())


def _entropy(value: str) -> float:
    if not value:
        return 0.0
    counts = Counter(value)
    length = len(value)
    return -sum((count / length) * math.log2(count / length) for count in counts.values())


def _path_text(parts: tuple[str, ...]) -> str:
    return "$" + "".join(f"[{part}]" if part.isdigit() else f".{part}" for part in parts)


@dataclass(frozen=True)
class RedactionFinding:
    path: str
    reason: str


@dataclass(frozen=True)
class RedactionResult:
    value: Any
    findings: tuple[RedactionFinding, ...]
    source_sha256: str
    redacted_sha256: str

    def metadata(self) -> dict[str, Any]:
        return {
            "redacted": bool(self.findings),
            "redaction_count": len(self.findings),
            "redacted_paths": [finding.path for finding in self.findings],
            "reason_counts": dict(
                Counter(finding.reason for finding in self.findings)
            ),
            "source_sha256": self.source_sha256,
            "redacted_sha256": self.redacted_sha256,
            "raw_values_retained": False,
        }


class GauntletArgumentRedactor:
    """Recursively redact JSON-like Gauntlet values before any write boundary."""

    def __init__(
        self,
        policy: dict[str, Any],
        *,
        registry: SchemaRegistry | None = None,
    ):
        self.registry = registry or SchemaRegistry()
        self.registry.validate(_SCHEMA_NAME, policy)
        self.policy = policy
        self.replacement: str = policy["replacement"]
        self.key_fragments = tuple(policy["sensitive_key_fragments"])
        try:
            self.patterns = tuple(
                (item["id"], re.compile(item["pattern"]))
                for item in policy["content_patterns"]
            )
        except re.error as exc:
            raise ContractError(f"invalid Gauntlet redaction pattern: {exc}") from exc
        unknown = policy["unknown_string_policy"]
        self.minimum_length = int(unknown["minimum_length"])
        self.minimum_entropy = float(unknown["minimum_entropy"])
        self.maximum_whitespace_ratio = float(unknown["maximum_whitespace_ratio"])

    @classmethod
    def from_file(
        cls,
        path: str | Path,
        *,
        registry: SchemaRegistry | None = None,
    ) -> "GauntletArgumentRedactor":
        value = load_json(Path(path))
        if not isinstance(value, dict):
            raise ContractError("Gauntlet redaction policy must be a JSON object")
        return cls(value, registry=registry)

    def redact(self, value: Any) -> RedactionResult:
        self._validate_json_like(value, path=())
        findings: list[RedactionFinding] = []
        redacted = self._redact_value(value, path=(), findings=findings)
        return RedactionResult(
            value=redacted,
            findings=tuple(findings),
            source_sha256=digest_json(value),
            redacted_sha256=digest_json(redacted),
        )

    def _validate_json_like(self, value: Any, *, path: tuple[str, ...]) -> None:
        if isinstance(value, dict):
            for key, child in value.items():
                if not isinstance(key, str):
                    raise ContractError(
                        f"Gauntlet payload key at {_path_text(path)} must be a string"
                    )
                self._validate_json_like(child, path=(*path, key))
            return
        if isinstance(value, (list, tuple)):
            for index, child in enumerate(value):
                self._validate_json_like(child, path=(*path, str(index)))
            return
        if not isinstance(value, _JSON_SCALARS):
            raise ContractError(
                f"Gauntlet payload at {_path_text(path)} is not JSON-compatible: "
                f"{type(value).__name__}"
            )

    def _redact_value(
        self,
        value: Any,
        *,
        path: tuple[str, ...],
        findings: list[RedactionFinding],
    ) -> Any:
        if isinstance(value, dict):
            output: dict[str, Any] = {}
            for key, child in value.items():
                child_path = (*path, key)
                normalized = _normalize_key(key)
                matched_fragment = next(
                    (fragment for fragment in self.key_fragments if fragment in normalized),
                    None,
                )
                if matched_fragment is not None:
                    output[key] = self._redact_subtree(
                        child,
                        path=child_path,
                        findings=findings,
                        reason=f"sensitive_key:{matched_fragment}",
                    )
                else:
                    output[key] = self._redact_value(
                        child, path=child_path, findings=findings
                    )
            return output
        if isinstance(value, (list, tuple)):
            return [
                self._redact_value(
                    child, path=(*path, str(index)), findings=findings
                )
                for index, child in enumerate(value)
            ]
        if isinstance(value, str):
            reason = self._string_reason(value)
            if reason is not None:
                findings.append(RedactionFinding(_path_text(path), reason))
                return self.replacement
        return value

    def _redact_subtree(
        self,
        value: Any,
        *,
        path: tuple[str, ...],
        findings: list[RedactionFinding],
        reason: str,
    ) -> Any:
        if isinstance(value, dict):
            if not value:
                findings.append(RedactionFinding(_path_text(path), reason))
                return {}
            return {
                key: self._redact_subtree(
                    child,
                    path=(*path, key),
                    findings=findings,
                    reason=reason,
                )
                for key, child in value.items()
            }
        if isinstance(value, (list, tuple)):
            if not value:
                findings.append(RedactionFinding(_path_text(path), reason))
                return []
            return [
                self._redact_subtree(
                    child,
                    path=(*path, str(index)),
                    findings=findings,
                    reason=reason,
                )
                for index, child in enumerate(value)
            ]
        findings.append(RedactionFinding(_path_text(path), reason))
        return self.replacement

    def _string_reason(self, value: str) -> str | None:
        for pattern_id, pattern in self.patterns:
            if pattern.search(value):
                return f"content_pattern:{pattern_id}"
        if len(value) < self.minimum_length:
            return None
        whitespace_ratio = sum(character.isspace() for character in value) / len(value)
        if whitespace_ratio > self.maximum_whitespace_ratio:
            return None
        if _entropy(value) >= self.minimum_entropy:
            return "unknown_high_entropy_string"
        return None


class GauntletEvidenceBoundary:
    """Publish only one centrally redacted event to every Gauntlet evidence sink."""

    def __init__(self, redactor: GauntletArgumentRedactor):
        self.redactor = redactor

    def prepare(self, event_type: str, payload: dict[str, Any]) -> dict[str, Any]:
        if not event_type:
            raise ContractError("Gauntlet event type is required")
        if not isinstance(payload, dict):
            raise ContractError("Gauntlet event payload must be an object")
        result = self.redactor.redact(payload)
        return {
            "type": event_type,
            "payload": result.value,
            "redaction": result.metadata(),
        }

    def publish(
        self,
        event_type: str,
        payload: dict[str, Any],
        *,
        journal_path: str | Path,
        progress_observers: Iterable[ProgressObserver] = (),
        event_observers: Iterable[EventObserver] = (),
        trace_path: str | Path | None = None,
        artifact_path: str | Path | None = None,
    ) -> dict[str, Any]:
        prepared = self.prepare(event_type, payload)
        journal = Path(journal_path)
        journal.parent.mkdir(parents=True, exist_ok=True)
        with journal.open("ab") as stream:
            stream.write(canonical_json(prepared) + b"\n")
            stream.flush()
            os.fsync(stream.fileno())

        for observer in progress_observers:
            try:
                observer(event_type, prepared["payload"])
            except Exception:
                continue
        for observer in event_observers:
            try:
                observer(prepared)
            except Exception:
                continue

        for optional_path in (trace_path, artifact_path):
            if optional_path is None:
                continue
            target = Path(optional_path)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(canonical_json(prepared) + b"\n")
        return prepared
