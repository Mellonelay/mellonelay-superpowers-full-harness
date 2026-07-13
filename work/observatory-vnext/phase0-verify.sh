#!/usr/bin/env bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
python3 - <<'PY'
import hashlib,json,subprocess
from pathlib import Path
p=Path('work/observatory-vnext')
b=json.loads((p/'baseline.json').read_text())
a=json.loads((p/'mission-anchor.json').read_text())
core={k:v for k,v in a.items() if k!='anchor_digest'}
assert hashlib.sha256(json.dumps(core,sort_keys=True,separators=(',',':')).encode()).hexdigest()==a['anchor_digest']
assert b['tag']=='v0.2.0'
assert b['commit']=='856d29b9a0c7bce0f8acc447a373cebc63e09844'
assert hashlib.sha256(Path('graphify-out/graph.json').read_bytes()).hexdigest()==b['graph_sha256']
assert hashlib.sha256(Path('graphify-out/GRAPH_REPORT.md').read_bytes()).hexdigest()==b['graph_report_sha256']
assert b['authorization']=={'phases':[0,1,2,3,4,5,6],'merge':False,'deploy':False,'replace_architecture':False}
print('PHASE0_ARTIFACTS_VALID=YES')
PY
