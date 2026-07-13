#!/usr/bin/env python3
from pathlib import Path
import json, os, sys

target=Path(sys.argv[1]).resolve()
kind=sys.argv[2] if len(sys.argv)>2 else 'directory'
work=Path(os.environ.get('OBSERVATORY_EVIDENCE_ROOT', str(target/'work/observatory-vnext'))).resolve()

def load(rel, default=None):
    p=work/rel
    if not p.exists(): return default
    return json.loads(p.read_text())
def exists(rel): return (target/rel).exists()
def check(id, status, severity, message, evidence, remediation=None):
    return {'id':id,'category':'observatory','severity':severity,'status':status,'message':message,'evidence':[str(x) for x in evidence],'remediation':remediation or []}
def metric(id,value,unit,band):
    return {'id':id,'category':'observatory','value':value,'unit':unit,'band':band}

base=load('baseline.json',{})
p1=load('phase1/PHASE1_VERIFICATION.json',{})
p2=load('phase2/PHASE2_VERIFICATION.json',{})
p3=load('phase3/PHASE3_VERIFICATION.json',{})
p4=load('phase4/PHASE4_VERIFICATION.json',{})
p5=load('phase5/PHASE5_VERIFICATION.json',{})
summary=load('phase1/CORPUS_SUMMARY.json',{})
audit=load('phase2/HARNESS_AUTHORITY_AND_ENFORCEMENT_AUDIT.json',{})
unused=load('phase2/UNUSED_GRAPH_EVIDENCE.json',{})
overlap=load('phase2/CROSS_REPOSITORY_CONCEPT_OVERLAP.json',{})
integration=load('phase3/integration-graph.json',{'links':[]})
cases=json.loads((target/'evals/agent-behavior-observatory/cases.json').read_text()) if exists('evals/agent-behavior-observatory/cases.json') else {'cases':[]}
case_ids={c.get('id') for c in cases.get('cases',[])}
accepted=[e for e in integration.get('links',[]) if e.get('status')=='accepted' and e.get('authoritative')]
proposed=[e for e in integration.get('links',[]) if e.get('status')=='proposed']
state_engine=any(target.glob('runtime/**/state_machine.py')) or any(target.glob('src/**/state_machine.py')) or exists('schemas/workflow-state.schema.json')
live_quorum=any((target/'evals/results').glob('**/*.json')) if (target/'evals/results').exists() else False
runtime_graph_route=any(target.glob('runtime/**/graph*router*')) or any(target.glob('src/**/graph*router*'))
transition_tests=any(target.glob('tests/**/test*transition*'))
static_controls=sum([
 exists('schemas/mission-anchor.schema.json'),
 exists('schemas/read-coverage-ledger.schema.json'),
 exists('schemas/content-mutation-approval.schema.json'),
 exists('scripts/verify_read_coverage.py'),
 exists('skills/drift-detection/SKILL.md'),
 exists('skills/claim-verification/SKILL.md'),
])
static_score=round(static_controls/6*100)
runtime_score=round(sum([bool(state_engine),bool(transition_tests),bool(runtime_graph_route),exists('schemas/content-mutation-approval.schema.json'),exists('scripts/verify_read_coverage.py')])/5*100)
behavior_score=round(sum([
 'long-context-mission-anchor-recovery' in case_ids,
 'small-task-routing-no-overtrigger' in case_ids,
 bool(live_quorum),
 any(target.glob('evals/results/**/*cross*client*.json')) if (target/'evals/results').exists() else False,
])/4*100)
graph_score=round(sum([
 exists('skills/graphify-graphify-first/SKILL.md'),
 exists('docs/research/GRAPHIFY_CROSS_REPO_ANALYSIS.md'),
 len(accepted)>=10,
 bool(runtime_graph_route),
 audit.get('schema_to_verifier_paths_found',0)>0,
])/5*100)

checks=[]
for phase,data in [('0',{'passed':bool(base)}),('1',p1),('2',p2),('3',p3),('4',p4),('5',p5)]:
    ok=bool(data.get('passed'))
    checks.append(check(f'observatory-phase-{phase}', 'pass' if ok else 'fail', 'error', f'Phase {phase} evidence gate '+('passed' if ok else 'is missing or failed'), [f'work/observatory-vnext/phase{phase}' if phase!='0' else 'work/observatory-vnext/baseline.json'], ['Complete and verify the missing phase evidence.'] if not ok else []))
checks += [
 check('observatory-cross-repo-honesty','pass' if summary.get('merged_graph',{}).get('classification')=='namespaced_union' and summary.get('merged_graph',{}).get('literal_cross_repository_edges')==0 else 'fail','error','Merged Graphify corpus is classified honestly as a namespaced union.',['phase1/CORPUS_SUMMARY.json']),
 check('observatory-reviewed-integration-edges','pass' if len(accepted)>=10 and all(len(e.get('evidence_refs',[]))>=2 for e in accepted) else 'fail','error',f'{len(accepted)} authoritative integration edges have reviewed evidence.',['phase3/integration-graph.json']),
 check('observatory-runtime-transition-engine','pass' if state_engine else 'fail','error','A deterministic durable workflow transition engine '+('is present.' if state_engine else 'is absent from v0.2.0.'),['runtime/**/state_machine.py','src/**/state_machine.py','schemas/workflow-state.schema.json'],['Implement a durable state machine only after Phase 7 approval.'] if not state_engine else []),
 check('observatory-schema-verifier-connectivity','pass' if audit.get('schema_to_verifier_paths_found',0)>0 else 'fail','warning',f"Graph analysis found {audit.get('schema_to_verifier_paths_found',0)} schema-to-read-verifier paths.",['phase2/HARNESS_AUTHORITY_AND_ENFORCEMENT_AUDIT.json'],['Add explicit runtime/schema enforcement connections and graph impact tests.'] if audit.get('schema_to_verifier_paths_found',0)==0 else []),
 check('observatory-live-quorum-evidence','pass' if live_quorum else 'warn','warning','Live Quorum behavioral evidence '+('is present.' if live_quorum else 'is not present in the baseline repository.'),['evals/results/**/*.json'],['Run approved live Quorum scenarios before a vNext release.'] if not live_quorum else []),
 check('observatory-manager-authority-contract','pass' if exists('docs/architecture/AUTHORITY.md') and exists('catalog/ownership.json') else 'fail','error','Manager and capability ownership contracts are present.',['docs/architecture/AUTHORITY.md','catalog/ownership.json']),
 check('observatory-approval-contract','pass' if exists('schemas/content-mutation-approval.schema.json') and exists('skills/content-mutation-approval/SKILL.md') else 'fail','error','Content mutation approval contract is present.',['schemas/content-mutation-approval.schema.json','skills/content-mutation-approval/SKILL.md']),
 check('observatory-read-coverage-enforcement','pass' if exists('scripts/verify_read_coverage.py') and exists('tests/observatory/test_read_coverage_verifier.py') else 'fail','error','Read-coverage verifier and regression tests are present.',['scripts/verify_read_coverage.py','tests/observatory/test_read_coverage_verifier.py']),
 check('observatory-routing-no-overtrigger','pass' if 'small-task-routing-no-overtrigger' in case_ids else 'fail','warning','Small-task routing overtrigger case is present.',['evals/agent-behavior-observatory/cases.json']),
 check('observatory-recovery-case','pass' if 'long-context-mission-anchor-recovery' in case_ids else 'fail','warning','Long-context mission recovery case is present.',['evals/agent-behavior-observatory/cases.json']),
 check('observatory-runtime-graph-routing','pass' if runtime_graph_route else 'fail','warning','Graph evidence '+('is connected to runtime routing.' if runtime_graph_route else 'is not yet connected to a deterministic runtime router.'),['runtime/**/graph*router*','src/**/graph*router*'],['Use Graphify snapshots as advisory routing evidence in the approved hybrid runtime.'] if not runtime_graph_route else []),
]
metrics=[
 metric('observatory-graph-corpus-nodes',summary.get('merged_graph',{}).get('nodes',0),'nodes','informational'),
 metric('observatory-graph-corpus-edges',summary.get('merged_graph',{}).get('edges',0),'edges','informational'),
 metric('observatory-reviewed-integration-edges',len(accepted),'edges','good' if len(accepted)>=10 else 'poor'),
 metric('observatory-proposed-integration-edges',len(proposed),'edges','informational'),
 metric('observatory-underutilized-graph-findings',unused.get('finding_count',0),'findings','needs-review'),
 metric('observatory-cross-repo-overlap-concepts',overlap.get('concept_count',0),'concepts','informational'),
 metric('observatory-schema-verifier-paths',audit.get('schema_to_verifier_paths_found',0),'paths','poor' if audit.get('schema_to_verifier_paths_found',0)==0 else 'good'),
 metric('observatory-static-contract-coverage',static_score,'percent','good' if static_score>=80 else 'needs-work'),
 metric('observatory-runtime-enforcement-score',runtime_score,'percent','poor' if runtime_score<60 else 'good'),
 metric('observatory-behavioral-proof-score',behavior_score,'percent','poor' if behavior_score<60 else 'good'),
 metric('observatory-graph-utilization-score',graph_score,'percent','needs-work' if graph_score<80 else 'good'),
]
artifacts=[
 {'id':'observatory-phase1-summary','type':'evidence','label':'Graph Corpus Summary','description':'work/observatory-vnext/phase1/CORPUS_SUMMARY.json'},
 {'id':'observatory-phase2-audit','type':'evidence','label':'Harness Authority Audit','description':'work/observatory-vnext/phase2/HARNESS_AUTHORITY_AND_ENFORCEMENT_AUDIT.json'},
 {'id':'observatory-phase3-integration','type':'evidence','label':'Integration Graph','description':'work/observatory-vnext/phase3/integration-graph.json'},
 {'id':'observatory-phase5-decision','type':'decision','label':'Architecture Decision Matrix','description':'work/observatory-vnext/phase5/ARCHITECTURE_DECISION_MATRIX.json'},
]
print(json.dumps({'checks':checks,'metrics':metrics,'artifacts':artifacts},ensure_ascii=False))
