#!/usr/bin/env python3
from __future__ import annotations
import json, re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FRONTMATTER = re.compile(r"\A---\s*\n(?P<body>.*?)\n---\s*\n", re.DOTALL)
FIELD = re.compile(r"(?m)^(?P<key>[A-Za-z0-9_-]+):\s*(?P<value>.+?)\s*$")
YAML_VALUE = re.compile(r'(?m)^\s*(?P<key>display_name|short_description):\s*["\']?(?P<value>.*?)["\']?\s*$')


def _inside(path: Path, root: Path) -> bool:
    try: path.resolve().relative_to(root.resolve()); return True
    except ValueError: return False


def validate(root: Path = ROOT) -> list[str]:
    errors=[]; manifest_dir=root/'.codex-plugin'; manifest_path=manifest_dir/'plugin.json'
    if not manifest_path.is_file(): return ['missing .codex-plugin/plugin.json']
    extras=sorted(str(p.relative_to(root)) for p in manifest_dir.iterdir() if p.name!='plugin.json')
    if extras: errors.append('only plugin.json may be stored in .codex-plugin: '+','.join(extras))
    try: manifest=json.loads(manifest_path.read_text(encoding='utf-8'))
    except Exception as exc: return [f'invalid plugin manifest: {exc}']
    for key in ('name','version','description'):
        if not isinstance(manifest.get(key),str) or not manifest[key].strip(): errors.append(f'manifest field required: {key}')
    if 'hooks' in manifest: errors.append('manifest must omit hooks; hooks/hooks.json is auto-discovered')
    if isinstance(manifest.get('name'),str) and not NAME.fullmatch(manifest['name']): errors.append('plugin name must be stable kebab-case')
    if manifest.get('skills') != './skills/': errors.append('skills path must be ./skills/')
    def check_path(label: str, value: Any):
        if not isinstance(value,str): return
        if not value.startswith('./'): errors.append(f'{label} path must start with ./: {value}'); return
        target=root/value[2:]
        if not _inside(target, root): errors.append(f'{label} path escapes plugin root: {value}')
        elif not target.exists(): errors.append(f'{label} path does not exist: {value}')
    for key in ('skills','mcpServers','apps'): check_path(key,manifest.get(key))
    mcp_path=root/'.mcp.json'
    if manifest.get('mcpServers') == './.mcp.json' and mcp_path.is_file():
        try: mcp=json.loads(mcp_path.read_text(encoding='utf-8'))
        except Exception as exc: errors.append(f'invalid MCP declaration: {exc}'); mcp={}
        server=mcp.get('mcpServers',{}).get('mellonelay-second-brain',{}) if isinstance(mcp,dict) else {}
        if server.get('bearer_token_env_var') != 'MELLONELAY_SECOND_BRAIN_TOKEN': errors.append('Second Brain must use MELLONELAY_SECOND_BRAIN_TOKEN')
        url=server.get('url')
        if not isinstance(url,str) or not url.startswith('https://') or not url.endswith('/mcp'): errors.append('Second Brain MCP URL must be an HTTPS /mcp endpoint')
    interface=manifest.get('interface',{})
    if isinstance(interface,dict):
        for key in ('composerIcon','logo'): check_path('interface.'+key,interface.get(key))
        for item in interface.get('screenshots',[]) if isinstance(interface.get('screenshots',[]),list) else []: check_path('interface.screenshots',item)
    skills=root/'skills'; skill_files=sorted(skills.glob('*/SKILL.md'))
    if not skill_files: errors.append('plugin must bundle at least one skill')
    seen=set()
    for skill_file in skill_files:
        text=skill_file.read_text(encoding='utf-8'); match=FRONTMATTER.search(text)
        rel=str(skill_file.relative_to(root))
        if not match: errors.append(f'{rel}: missing YAML frontmatter'); continue
        fields={m.group('key'):m.group('value').strip().strip('"').strip("'") for m in FIELD.finditer(match.group('body'))}
        name=fields.get('name',''); desc=fields.get('description','')
        if not name or not desc: errors.append(f'{rel}: name and description are required')
        if name != skill_file.parent.name: errors.append(f'{rel}: name/path mismatch')
        if name in seen: errors.append(f'duplicate skill name: {name}')
        seen.add(name)
        meta=skill_file.parent/'agents'/'openai.yaml'
        if not meta.is_file(): errors.append(f'{rel}: missing agents/openai.yaml'); continue
        values={m.group('key'):m.group('value').strip() for m in YAML_VALUE.finditer(meta.read_text(encoding='utf-8'))}
        if not values.get('display_name'): errors.append(f'{meta.relative_to(root)}: display_name required')
        short=values.get('short_description','')
        if not short: errors.append(f'{meta.relative_to(root)}: short_description required')
        if len(short)>100: errors.append(f'{meta.relative_to(root)}: short_description exceeds 100 chars')
        if len(short)==100 and short[-1].isalnum(): errors.append(f'{meta.relative_to(root)}: short_description appears hard-truncated')
    return errors


def main() -> int:
    errors=validate(); print(json.dumps({'valid':not errors,'skills':len(list((ROOT/'skills').glob('*/SKILL.md'))),'errors':errors},indent=2)); return 0 if not errors else 1
if __name__=='__main__': raise SystemExit(main())
