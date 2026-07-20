from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable

from runtime.observatory.common import digest_json

_ALLOWED = {"codebase-memory", "crawl4ai-rag", "documentation", "runtime", "ci", "database"}


@dataclass(frozen=True)
class SecondBrainRecord:
    provider: str
    source_id: str
    claim_id: str
    content_sha256: str
    generated: bool
    independent: bool
    payload: dict[str, Any]


@dataclass(frozen=True)
class SecondBrainResult:
    records: tuple[SecondBrainRecord, ...]
    duplicates: tuple[str, ...]

    def summary(self) -> dict[str, Any]:
        return {
            "accepted": len(self.records),
            "duplicates": len(self.duplicates),
            "independent_evidence_count": sum(1 for item in self.records if item.independent),
            "untrusted_data": True,
            "execution_authority": "none",
            "completion_authority": "none",
            "self_routing": False,
        }

    def export_handoff(self, path: str | Path, *, mission_id: str) -> dict[str, Any]:
        if not mission_id:
            raise ValueError("mission_id is required")
        payload = {
            "schema_version": 1,
            "mission_id": mission_id,
            "records": [asdict(item) for item in self.records],
            "duplicates": list(self.duplicates),
            "untrusted_data": True,
            "execution_authority": "none",
            "completion_authority": "none",
            "repository_boundary": "portable-separate-repository-handoff",
        }
        payload["bundle_sha256"] = digest_json(payload)
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        temporary = destination.with_suffix(destination.suffix + ".tmp")
        temporary.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        os.replace(temporary, destination)
        return payload


class SecondBrainAdapter:
    def ingest(self, values: Iterable[dict[str, Any]]) -> SecondBrainResult:
        records: list[SecondBrainRecord] = []
        duplicates: list[str] = []
        seen: set[str] = set()
        for index, value in enumerate(values):
            provider = value.get("provider")
            if provider not in _ALLOWED:
                raise ValueError(f"unsupported second-brain provider: {provider}")
            if not value.get("source_id") or not value.get("claim_id") or not isinstance(value.get("payload"), dict):
                raise ValueError(f"invalid second-brain record {index}")
            digest = digest_json(value["payload"])
            if digest in seen:
                duplicates.append(f"{provider}:{value['source_id']}:{value['claim_id']}")
                continue
            seen.add(digest)
            generated = bool(value.get("generated", False))
            records.append(
                SecondBrainRecord(
                    provider,
                    value["source_id"],
                    value["claim_id"],
                    digest,
                    generated,
                    bool(value.get("independent", True)) and not generated,
                    value["payload"],
                )
            )
        return SecondBrainResult(tuple(records), tuple(duplicates))
