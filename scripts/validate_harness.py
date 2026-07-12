#!/usr/bin/env python3
from pathlib import Path
import json,re,sys
root=Path(__file__).resolve().parents[1]
errors=[]; paths=[]
for p in root.glob("skills/**/SKILL.md"):
 t=p.read_text(errors="ignore")
 m=re.search(r"(?m)^name:\s*[\"\']?([^\"\'\n]+)",t)
 if not m: errors.append(f"missing name: {p}"); continue
 n=m.group(1).strip()
 if n != p.parent.name: errors.append(f"name/path mismatch {n} != {p.parent.name}: {p}")
 paths.append(str(p.relative_to(root)))
for f in [".codex-plugin/plugin.json","catalog/skills.json","catalog/ownership.json","schemas/intent-contract.schema.json","schemas/isc.schema.json","schemas/evidence.schema.json"]:
 p=root/f
 if not p.exists(): errors.append(f"missing {f}"); continue
 if p.suffix==".json":
  try: json.loads(p.read_text())
  except Exception as e: errors.append(f"invalid json {f}: {e}")
cat=json.loads((root/"catalog/skills.json").read_text())
ids=[x["id"] for x in cat]
if len(ids)!=len(set(ids)): errors.append("duplicate qualified catalog IDs")
print(json.dumps({"skills":len(paths),"errors":errors},indent=2))
sys.exit(1 if errors else 0)
