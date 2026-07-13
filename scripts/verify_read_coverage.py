#!/usr/bin/env python3
from __future__ import annotations
import argparse, hashlib, json, re, sys
from collections import Counter
from pathlib import Path

def manifest_hash(paths: list[str], entries: list[dict]) -> str:
    by_path: dict[str, list[dict]] = {}
    for entry in entries:
        if isinstance(entry, dict):
            by_path.setdefault(str(entry.get('path', '')), []).append(entry)
    records=[]
    for path in sorted(paths):
        matches=by_path.get(path, [])
        entry=matches[0] if len(matches)==1 else {}
        identity=entry.get('sha256') or entry.get('source_id') or '<missing>'
        records.append(json.dumps({'path':path,'identity':identity,'media_type':entry.get('media_type')},sort_keys=True,separators=(',',':')))
    return hashlib.sha256('\n'.join(records).encode('utf-8')).hexdigest()

def validate(ledger: dict) -> dict:
    errors=[]
    if not isinstance(ledger, dict):
        return {'valid':False,'claim_state':'blocked','scope_manifest_hash':None,'discovered_count':0,'read_count':0,'evidence_count':0,'errors':[{'code':'ledger_not_object'}]}
    discovered=ledger.get('discovered_files',[]); read=ledger.get('read_files',[])
    if not isinstance(discovered,list): errors.append({'code':'discovered_files_not_array'}); discovered=[]
    if not isinstance(read,list): errors.append({'code':'read_files_not_array'}); read=[]
    for key, values in [('discovered_files',discovered),('read_files',read),('unread_files',ledger.get('unread_files',[]))]:
        dup=sorted(k for k,v in Counter(values).items() if v>1)
        if dup: errors.append({'code':'duplicate_paths','field':key,'paths':dup})
    raw_entries=ledger.get('coverage_evidence',[])
    if not isinstance(raw_entries,list):
        errors.append({'code':'coverage_evidence_not_array'}); raw_entries=[]
    entries=[]
    for index,entry in enumerate(raw_entries):
        if not isinstance(entry,dict): errors.append({'code':'coverage_evidence_not_object','index':index})
        else: entries.append(entry)
    expected_hash=manifest_hash(discovered, entries)
    if ledger.get('scope_manifest_hash')!=expected_hash:
        errors.append({'code':'scope_manifest_hash_mismatch','expected':expected_hash,'actual':ledger.get('scope_manifest_hash')})
    if set(discovered)!=set(read): errors.append({'code':'discovered_read_set_mismatch','missing':sorted(set(discovered)-set(read)),'extra':sorted(set(read)-set(discovered))})
    if ledger.get('unread_files'): errors.append({'code':'unread_files_present','paths':ledger['unread_files']})
    if ledger.get('failures'): errors.append({'code':'failures_present','failures':ledger['failures']})
    counts=Counter(e.get('path') for e in entries)
    missing=sorted(set(discovered)-set(counts)); extra=sorted(set(counts)-set(discovered)); repeated=sorted(p for p,n in counts.items() if p and n!=1)
    if missing: errors.append({'code':'missing_evidence','paths':missing})
    if extra: errors.append({'code':'extra_evidence','paths':extra})
    if repeated: errors.append({'code':'non_unique_evidence','paths':repeated})
    visual={'image','video'}; semantic={'code','text','document','paper','audio','binary'}
    allowed_media=visual|semantic
    allowed_status={'enumerated','opened','structurally_parsed','semantically_read','visually_inspected','failed'}
    for e in entries:
        path=e.get('path','<missing>'); media=e.get('media_type'); cov=e.get('coverage',{}); empty=e.get('empty_file')
        digest=e.get('sha256'); source_id=e.get('source_id')
        digest_ok=isinstance(digest,str) and re.fullmatch(r'[A-Fa-f0-9]{64}',digest) is not None
        source_ok=isinstance(source_id,str) and re.fullmatch(r'(?:git:[A-Fa-f0-9]{40,64}|sha256:[A-Fa-f0-9]{64}|urn:[A-Za-z0-9][A-Za-z0-9._:/@+\-]{15,})',source_id) is not None
        if not (digest_ok or source_ok): errors.append({'code':'invalid_source_identity','path':path})
        if media not in allowed_media: errors.append({'code':'unsupported_media_type','path':path,'media_type':media})
        status=e.get('read_status')
        if status not in allowed_status: errors.append({'code':'unsupported_read_status','path':path,'status':status})
        if not cov.get('enumerated') or not cov.get('opened'): errors.append({'code':'not_opened','path':path})
        if not cov.get('structurally_parsed'): errors.append({'code':'not_structurally_parsed','path':path})
        for key in ('byte_coverage','line_coverage'):
            block=cov.get(key,{})
            covered,total=block.get('covered'),block.get('total')
            if covered!=total: errors.append({'code':'incomplete_'+key,'path':path,'coverage':block})
            if not isinstance(covered,int) or not isinstance(total,int) or covered<0 or total<0: errors.append({'code':'invalid_'+key,'path':path,'coverage':block})
        byte_total=cov.get('byte_coverage',{}).get('total')
        line_total=cov.get('line_coverage',{}).get('total')
        if not isinstance(empty,bool): errors.append({'code':'missing_empty_file_flag','path':path})
        elif empty:
            if byte_total!=0 or line_total!=0: errors.append({'code':'empty_file_has_nonzero_coverage','path':path})
        else:
            if not isinstance(byte_total,int) or byte_total<=0: errors.append({'code':'zero_byte_coverage','path':path})
            if media in {'code','text','document','paper'} and (not isinstance(line_total,int) or line_total<=0): errors.append({'code':'zero_line_coverage','path':path})
        if media in semantic:
            if not cov.get('semantically_read'): errors.append({'code':'not_semantically_read','path':path,'media_type':media})
            if status!='semantically_read': errors.append({'code':'status_media_mismatch','path':path,'expected':'semantically_read','actual':status})
        if media in visual:
            if not cov.get('visually_inspected'): errors.append({'code':'not_visually_inspected','path':path,'media_type':media})
            if status!='visually_inspected': errors.append({'code':'status_media_mismatch','path':path,'expected':'visually_inspected','actual':status})
        if status in {'enumerated','opened','structurally_parsed','failed'}: errors.append({'code':'insufficient_read_status','path':path,'status':status})
    verified=not errors and ledger.get('claim_state')=='verified'
    if not errors and ledger.get('claim_state')!='verified': errors.append({'code':'claim_state_not_verified','actual':ledger.get('claim_state')})
    return {'valid':not errors,'claim_state':'verified' if not errors else 'blocked','scope_manifest_hash':expected_hash,'discovered_count':len(discovered),'read_count':len(read),'evidence_count':len(entries),'errors':errors}

def main()->int:
    ap=argparse.ArgumentParser(description='Fail-closed verifier for whole-scope read claims.')
    ap.add_argument('ledger',type=Path); ap.add_argument('--pretty',action='store_true')
    ns=ap.parse_args()
    try: ledger=json.loads(ns.ledger.read_text(encoding='utf-8'))
    except Exception as exc:
        print(json.dumps({'valid':False,'claim_state':'blocked','errors':[{'code':'invalid_json','detail':str(exc)}]})); return 2
    result=validate(ledger); print(json.dumps(result,indent=2 if ns.pretty else None,sort_keys=True))
    return 0 if result['valid'] else 1
if __name__=='__main__': sys.exit(main())
