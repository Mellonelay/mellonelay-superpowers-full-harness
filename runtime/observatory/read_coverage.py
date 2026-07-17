from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from typing import Any

from .common import ContractError
from .schema_registry import SchemaRegistry


MISSING = object()


class ReadCoverageVerifier:
    """Fail-closed verifier for whole-scope read claims.

    The shipped JSON Schema is the first enforcement boundary. Semantic checks
    then verify relationships that JSON Schema cannot express, such as exact
    discovered/read set equality and evidence-manifest identity.
    """

    SCHEMA_NAME = "read-coverage-ledger.schema.json"

    def __init__(self, schema_registry: SchemaRegistry | None = None):
        self.schema_registry = schema_registry

    @staticmethod
    def _validate_string_list_field(
        ledger: dict[str, Any], field: str, errors: list[dict[str, Any]]
    ) -> list[str]:
        raw = ledger.get(field, MISSING)
        if raw is MISSING:
            errors.append({"code": f"{field}_missing"})
            return []
        if not isinstance(raw, list):
            errors.append({"code": f"{field}_not_array"})
            return []
        values: list[str] = []
        for index, item in enumerate(raw):
            if not isinstance(item, str):
                errors.append(
                    {
                        "code": f"{field}_item_not_string",
                        "field": field,
                        "index": index,
                        "actual_type": type(item).__name__,
                    }
                )
                continue
            if not item:
                errors.append(
                    {"code": f"{field}_item_empty", "field": field, "index": index}
                )
                continue
            values.append(item)
        return values

    @staticmethod
    def _validate_evidence_entries(
        ledger: dict[str, Any], errors: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        raw_entries = ledger.get("coverage_evidence", MISSING)
        if raw_entries is MISSING:
            errors.append({"code": "coverage_evidence_missing"})
            return []
        if not isinstance(raw_entries, list):
            errors.append({"code": "coverage_evidence_not_array"})
            return []
        entries: list[dict[str, Any]] = []
        for index, entry in enumerate(raw_entries):
            if not isinstance(entry, dict):
                errors.append({"code": "coverage_evidence_not_object", "index": index})
                continue
            path = entry.get("path")
            if not isinstance(path, str):
                errors.append(
                    {
                        "code": "coverage_evidence_path_not_string",
                        "index": index,
                        "actual_type": type(path).__name__,
                    }
                )
                continue
            if not path:
                errors.append({"code": "coverage_evidence_path_empty", "index": index})
                continue
            entries.append(entry)
        return entries

    @staticmethod
    def manifest_hash(paths: list[str], entries: list[dict[str, Any]]) -> str:
        by_path: dict[str, list[dict[str, Any]]] = {}
        for entry in entries:
            by_path.setdefault(str(entry.get("path", "")), []).append(entry)
        records: list[str] = []
        for path in sorted(paths):
            matches = by_path.get(path, [])
            entry = matches[0] if len(matches) == 1 else {}
            identity = entry.get("sha256") or entry.get("source_id") or "<missing>"
            records.append(
                json.dumps(
                    {
                        "path": path,
                        "identity": identity,
                        "media_type": entry.get("media_type"),
                    },
                    sort_keys=True,
                    separators=(",", ":"),
                )
            )
        return hashlib.sha256("\n".join(records).encode("utf-8")).hexdigest()

    def validate(self, ledger: Any) -> dict[str, Any]:
        errors: list[dict[str, Any]] = []
        schema_valid = True
        try:
            registry = self.schema_registry or SchemaRegistry()
            registry.validate(self.SCHEMA_NAME, ledger)
        except ContractError as exc:
            schema_valid = False
            errors.append({"code": "schema_contract_invalid", "detail": str(exc)})

        schema_contract = {
            "schema": self.SCHEMA_NAME,
            "valid": schema_valid,
        }
        if not isinstance(ledger, dict):
            errors.append({"code": "ledger_not_object"})
            return {
                "valid": False,
                "claim_state": "blocked",
                "schema_contract": schema_contract,
                "scope_manifest_hash": None,
                "discovered_count": 0,
                "read_count": 0,
                "evidence_count": 0,
                "errors": errors,
            }

        discovered = self._validate_string_list_field(ledger, "discovered_files", errors)
        read = self._validate_string_list_field(ledger, "read_files", errors)
        unread = self._validate_string_list_field(ledger, "unread_files", errors)
        failures = self._validate_string_list_field(ledger, "failures", errors)

        for field, values in (
            ("discovered_files", discovered),
            ("read_files", read),
            ("unread_files", unread),
        ):
            duplicates = sorted(
                value for value, count in Counter(values).items() if count > 1
            )
            if duplicates:
                errors.append(
                    {"code": "duplicate_paths", "field": field, "paths": duplicates}
                )

        entries = self._validate_evidence_entries(ledger, errors)
        expected_hash = self.manifest_hash(discovered, entries)
        if ledger.get("scope_manifest_hash") != expected_hash:
            errors.append(
                {
                    "code": "scope_manifest_hash_mismatch",
                    "expected": expected_hash,
                    "actual": ledger.get("scope_manifest_hash"),
                }
            )

        if set(discovered) != set(read):
            errors.append(
                {
                    "code": "discovered_read_set_mismatch",
                    "missing": sorted(set(discovered) - set(read)),
                    "extra": sorted(set(read) - set(discovered)),
                }
            )
        if unread:
            errors.append({"code": "unread_files_present", "paths": unread})
        if failures:
            errors.append({"code": "failures_present", "failures": failures})

        counts = Counter(entry.get("path") for entry in entries)
        missing = sorted(set(discovered) - set(counts))
        extra = sorted(set(counts) - set(discovered))
        repeated = sorted(path for path, count in counts.items() if path and count != 1)
        if missing:
            errors.append({"code": "missing_evidence", "paths": missing})
        if extra:
            errors.append({"code": "extra_evidence", "paths": extra})
        if repeated:
            errors.append({"code": "non_unique_evidence", "paths": repeated})

        visual = {"image", "video"}
        semantic = {"code", "text", "document", "paper", "audio", "binary"}
        allowed_media = visual | semantic
        allowed_status = {
            "enumerated",
            "opened",
            "structurally_parsed",
            "semantically_read",
            "visually_inspected",
            "failed",
        }

        for entry in entries:
            path = entry.get("path", "<missing>")
            media = entry.get("media_type")
            raw_coverage = entry.get("coverage")
            if not isinstance(raw_coverage, dict):
                errors.append(
                    {
                        "code": "coverage_not_object",
                        "path": path,
                        "actual_type": type(raw_coverage).__name__,
                    }
                )
                coverage: dict[str, Any] = {}
            else:
                coverage = raw_coverage

            empty = entry.get("empty_file")
            digest = entry.get("sha256")
            source_id = entry.get("source_id")
            digest_ok = (
                isinstance(digest, str)
                and re.fullmatch(r"[A-Fa-f0-9]{64}", digest) is not None
            )
            source_ok = (
                isinstance(source_id, str)
                and re.fullmatch(
                    r"(?:git:[A-Fa-f0-9]{40,64}|sha256:[A-Fa-f0-9]{64}|urn:[A-Za-z0-9][A-Za-z0-9._:/@+\-]{15,})",
                    source_id,
                )
                is not None
            )
            if not (digest_ok or source_ok):
                errors.append({"code": "invalid_source_identity", "path": path})
            if media not in allowed_media:
                errors.append(
                    {"code": "unsupported_media_type", "path": path, "media_type": media}
                )

            status = entry.get("read_status")
            if status not in allowed_status:
                errors.append(
                    {"code": "unsupported_read_status", "path": path, "status": status}
                )
            if not coverage.get("enumerated") or not coverage.get("opened"):
                errors.append({"code": "not_opened", "path": path})
            if not coverage.get("structurally_parsed"):
                errors.append({"code": "not_structurally_parsed", "path": path})

            coverage_blocks: dict[str, dict[str, Any]] = {}
            for key in ("byte_coverage", "line_coverage"):
                raw_block = coverage.get(key)
                if not isinstance(raw_block, dict):
                    errors.append(
                        {
                            "code": f"invalid_{key}",
                            "path": path,
                            "coverage": raw_block,
                            "actual_type": type(raw_block).__name__,
                        }
                    )
                    block: dict[str, Any] = {}
                else:
                    block = raw_block
                coverage_blocks[key] = block
                covered, total = block.get("covered"), block.get("total")
                if covered != total:
                    errors.append(
                        {"code": f"incomplete_{key}", "path": path, "coverage": block}
                    )
                if (
                    not isinstance(covered, int)
                    or not isinstance(total, int)
                    or covered < 0
                    or total < 0
                ):
                    errors.append(
                        {"code": f"invalid_{key}", "path": path, "coverage": block}
                    )

            byte_total = coverage_blocks["byte_coverage"].get("total")
            line_total = coverage_blocks["line_coverage"].get("total")
            if not isinstance(empty, bool):
                errors.append({"code": "missing_empty_file_flag", "path": path})
            elif empty:
                if byte_total != 0 or line_total != 0:
                    errors.append(
                        {"code": "empty_file_has_nonzero_coverage", "path": path}
                    )
            else:
                if not isinstance(byte_total, int) or byte_total <= 0:
                    errors.append({"code": "zero_byte_coverage", "path": path})
                if media in {"code", "text", "document", "paper"} and (
                    not isinstance(line_total, int) or line_total <= 0
                ):
                    errors.append({"code": "zero_line_coverage", "path": path})

            if media in semantic:
                if not coverage.get("semantically_read"):
                    errors.append(
                        {"code": "not_semantically_read", "path": path, "media_type": media}
                    )
                if status != "semantically_read":
                    errors.append(
                        {
                            "code": "status_media_mismatch",
                            "path": path,
                            "expected": "semantically_read",
                            "actual": status,
                        }
                    )
            if media in visual:
                if not coverage.get("visually_inspected"):
                    errors.append(
                        {
                            "code": "not_visually_inspected",
                            "path": path,
                            "media_type": media,
                        }
                    )
                if status != "visually_inspected":
                    errors.append(
                        {
                            "code": "status_media_mismatch",
                            "path": path,
                            "expected": "visually_inspected",
                            "actual": status,
                        }
                    )
            if status in {"enumerated", "opened", "structurally_parsed", "failed"}:
                errors.append(
                    {"code": "insufficient_read_status", "path": path, "status": status}
                )

        if not errors and ledger.get("claim_state") != "verified":
            errors.append(
                {
                    "code": "claim_state_not_verified",
                    "actual": ledger.get("claim_state"),
                }
            )

        return {
            "valid": not errors,
            "claim_state": "verified" if not errors else "blocked",
            "schema_contract": schema_contract,
            "scope_manifest_hash": expected_hash,
            "discovered_count": len(discovered),
            "read_count": len(read),
            "evidence_count": len(entries),
            "errors": errors,
        }
