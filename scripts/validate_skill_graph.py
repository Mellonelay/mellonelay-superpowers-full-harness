#!/usr/bin/env python3
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
graph = json.loads((root / 'catalog' / 'skill-graph.json').read_text())
skills = json.loads((root / 'catalog' / 'skills.json').read_text())
known = {s['id'] for s in skills}
errors = []

for name in graph['mandatory_chain']:
    if name not in known:
        errors.append(f'missing mandatory skill: {name}')

for src, deps in graph['dependencies'].items():
    if src not in known:
        errors.append(f'missing source skill: {src}')
    for dep in deps:
        if dep not in known:
            errors.append(f'missing dependency: {dep}')

if errors:
    print('\n'.join(errors))
    raise SystemExit(1)

print('skill graph validation: PASS')
