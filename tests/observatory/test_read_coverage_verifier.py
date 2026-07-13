#!/usr/bin/env python3
from __future__ import annotations
import json, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; SCRIPT=ROOT/'scripts/verify_read_coverage.py'; FIX=ROOT/'tests/observatory/fixtures'
def run(path):
 p=subprocess.run([sys.executable,str(SCRIPT),str(path)],capture_output=True,text=True); return p.returncode,json.loads(p.stdout)
REGRESSIONS={
 'invalid-falsey-nonlist-fields.json':{'unread_files_not_array','failures_not_array'},
 'invalid-nonstring-path-entry.json':{'discovered_files_item_not_string','read_files_item_not_string'},
 'invalid-unhashable-path-entry.json':{'discovered_files_item_not_string','read_files_item_not_string'},
}
def error_codes(result):
 return {error['code'] for error in result['errors']}
def main():
 rc,res=run(FIX/'valid-full-read.json'); assert rc==0 and res['valid'] and res['claim_state']=='verified',res
 for name,expected in REGRESSIONS.items():
  rc,res=run(FIX/name); assert rc!=0 and not res['valid'] and res['claim_state']=='blocked',(name,res)
  assert expected<=error_codes(res),(name,res)
 for p in sorted(FIX.glob('invalid-*.json')):
  rc,res=run(p); assert rc!=0 and not res['valid'] and res['claim_state']=='blocked',(p,res)
 print('READ_COVERAGE_VERIFIER_PASS')
if __name__=='__main__': main()
