#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from scripts.skill_router import compile_route, load_inputs, suggest_candidates


def load(path: str):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def main() -> None:
    provenance = load("provenance/matt-skills-upstream-sync.json")
    assert provenance["upstream_commit"] == "9603c1cc8118d08bc1b3bf34cf714f62178dea3b"
    assert provenance["updated"] == ["matt-grilling", "matt-wayfinder"]

    grilling = (ROOT / "skills/matt-grilling/SKILL.md").read_text(encoding="utf-8")
    wayfinder = (ROOT / "skills/matt-wayfinder/SKILL.md").read_text(encoding="utf-8")
    assert "plan, decision, or idea" in grilling
    assert "decision tree" in grilling
    assert "decision tickets" in wayfinder
    for stale in ("/setup-matt-pocock-skills", "/grilling", "/domain-modeling", "/prototype", "/research"):
        assert stale not in wayfinder, stale

    for skill_id in ("matt-grilling", "matt-wayfinder"):
        suite = load(f"evals/{skill_id}/cases.json")
        assert suite["suite"] == skill_id
        assert len(suite["cases"]) == 3
        assert all(case["proof_class"] == "behavioral-evaluation" for case in suite["cases"])

    catalog, graph = load_inputs()
    nodes = graph["nodes"]
    assert {"matt-grilling", "matt-domain-modeling"} <= set(nodes["matt-wayfinder"]["requires"])
    grilling_suggestions = suggest_candidates("Grill this product idea before we decide.", catalog, graph, "engineering")
    assert grilling_suggestions[0]["id"] == "matt-grilling"
    wayfinder_suggestions = suggest_candidates("Create a multi-session decision map through the fog of war.", catalog, graph, "engineering")
    assert any(item["id"] == "matt-wayfinder" for item in wayfinder_suggestions)

    route = compile_route(
        candidates=["matt-wayfinder"],
        mode="full",
        profile="engineering",
        stage="discovery",
        request="Map a multi-session architecture decision effort.",
    )
    ordered = route["ordered_skills"]
    assert ordered.index("matt-grilling") < ordered.index("matt-wayfinder")
    assert ordered.index("matt-domain-modeling") < ordered.index("matt-wayfinder")
    print("MATT_UPSTREAM_SKILL_SYNC_PASS")


if __name__ == "__main__":
    main()
