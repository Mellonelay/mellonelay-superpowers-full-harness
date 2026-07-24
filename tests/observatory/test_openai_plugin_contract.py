#!/usr/bin/env python3
from __future__ import annotations
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.validate_openai_plugin_contract import validate
from scripts.sync_openai_skill_metadata import expected

assert validate(ROOT) == []
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    shutil.copytree(ROOT / ".codex-plugin", root / ".codex-plugin")
    shutil.copytree(ROOT / "skills", root / "skills")
    shutil.copytree(ROOT / "assets", root / "assets")
    shutil.copy2(ROOT / ".mcp.json", root / ".mcp.json")
    assert validate(root) == []
    (root / ".codex-plugin" / "extra.json").write_text("{}", encoding="utf-8")
    assert any("only plugin.json" in item for item in validate(root))
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    shutil.copytree(ROOT / ".codex-plugin", root / ".codex-plugin")
    shutil.copytree(ROOT / "skills", root / "skills")
    shutil.copytree(ROOT / "assets", root / "assets")
    shutil.copy2(ROOT / ".mcp.json", root / ".mcp.json")
    manifest = json.loads((root / ".codex-plugin/plugin.json").read_text())
    manifest["skills"] = "skills/"
    (root / ".codex-plugin/plugin.json").write_text(
        json.dumps(manifest), encoding="utf-8"
    )
    assert any("skills path must be ./skills/" in item for item in validate(root))

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    shutil.copytree(ROOT / ".codex-plugin", root / ".codex-plugin")
    shutil.copytree(ROOT / "skills", root / "skills")
    shutil.copytree(ROOT / "assets", root / "assets")
    shutil.copy2(ROOT / ".mcp.json", root / ".mcp.json")
    mcp = json.loads((root / ".mcp.json").read_text())
    mcp["mcpServers"]["mellonelay-second-brain"]["bearer_token_env_var"] = "MCP_TOKEN"
    (root / ".mcp.json").write_text(json.dumps(mcp), encoding="utf-8")
    assert any("MELLONELAY_SECOND_BRAIN_TOKEN" in item for item in validate(root))

with tempfile.TemporaryDirectory() as tmp:
    skill = Path(tmp) / "manual-skill"
    (skill / "agents").mkdir(parents=True)
    (skill / "SKILL.md").write_text(
        "---\nname: manual-skill\ndescription: Use when a manual-only workflow must preserve explicit invocation policy while refreshing metadata.\n---\n\n# Manual\n",
        encoding="utf-8",
    )
    (skill / "agents/openai.yaml").write_text(
        'policy:\n  allow_implicit_invocation: false\n\ninterface:\n  display_name: "Manual Skill"\n  short_description: "old"\n',
        encoding="utf-8",
    )
    generated = expected(skill)
    assert "allow_implicit_invocation: false" in generated
    assert 'display_name: "Manual Skill"' in generated

print("OPENAI_SKILL_PLUGIN_CONTRACT_PASS")
