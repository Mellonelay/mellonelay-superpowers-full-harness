#!/usr/bin/env python3
from pathlib import Path
from datetime import datetime, timezone
from collections import defaultdict
import json, re
import networkx as nx

RESEARCH=Path('/root/mellonelay-ai-harness-research')
REPO=RESEARCH/'repos'/'mellonelay-superpowers-full-harness'
WORK=REPO/'work'/'observatory-vnext'
P1=WORK/'phase1'; P2=WORK/'phase2'; P3=WORK/'phase3'
P3.mkdir(parents=True,exist_ok=True)
REPOS=['LifeOS','OBLITERATUS','agent-skills','graphify','hack-your-agent','mellonelay-superpowers-full-harness','skills']
NOW=datetime.now(timezone.utc).replace(microsecond=0).isoformat()

def dump(path,obj): path.write_text(json.dumps(obj,indent=2,sort_keys=True,ensure_ascii=False)+'\n')
def normalize(s): return re.sub(r'[^a-z0-9]+',' ',str(s).lower()).strip()
def load_graph(path):
    d=json.loads(path.read_text()); return d,d.get('nodes',[]),d.get('links',d.get('edges',[]))
def build_nx(d,nodes,links):
    G=nx.DiGraph() if d.get('directed') else nx.Graph()
    for n in nodes: G.add_node(str(n.get('id')),**n)
    for e in links:
        s,t=str(e.get('source')),str(e.get('target'))
        if s in G and t in G: G.add_edge(s,t,**e)
    return G

graphs={}
for repo in REPOS:
    d,n,l=load_graph(RESEARCH/'repos'/repo/'graphify-out'/'graph.json')
    graphs[repo]=build_nx(d,n,l)
summary=json.loads((P1/'CORPUS_SUMMARY.json').read_text())
concepts=json.loads((P2/'CROSS_REPOSITORY_CONCEPT_OVERLAP.json').read_text())['concepts']

def find_best(repo,terms):
    G=graphs[repo]; best=None
    for x,a in G.nodes(data=True):
        lab=normalize(a.get('label','')); src=normalize(a.get('source_file','')); score=0
        for term in terms:
            t=normalize(term)
            if lab==t: score=max(score,100)
            elif t and t in lab: score=max(score,70)
            if t and t in src: score=max(score,45)
        score+=min(G.degree(x),100)/100
        if score and (best is None or score>best[0]): best=(score,x,a)
    if not best: raise RuntimeError(f'No node for {repo}: {terms}')
    return best[1],best[2]

curated=[
 ('OBLITERATUS',['AbliterationPipeline'],['agent behavior observatory skill','agent-behavior-observatory/SKILL.md'],'adapts-safe-pattern','Central orchestration pattern becomes the observatory control loop.','No model-weight or safety-control modification logic transfers.',0.95),
 ('OBLITERATUS',['StageResult'],['behavior observation','behavior-observation.schema.json'],'architectural-analogue','Explicit stage result becomes a schema-backed behavior observation.','Analogue only; fields and authority remain harness-specific.',0.97),
 ('OBLITERATUS',['InformedAbliterationPipeline'],['agent behavior observatory skill'],'implements-pattern','Analysis-informed routing motivates measure-before-correction.','Only general evaluation architecture transfers.',0.93),
 ('OBLITERATUS',['ModelHandle'],['mission anchor','mission-anchor.schema.json'],'architectural-analogue','Authoritative state handle motivates durable mission authority.','Mission state is not model state and has no weight mutation capability.',0.88),
 ('graphify',['graphify','Graphify'],['graphify first','graphify-graphify-first/SKILL.md'],'supplies-evidence-to','Graphify repository intelligence supplies structural evidence to routing and audits.','Cannot prove runtime behavior, semantic reading, or approvals.',0.98),
 ('agent-skills',['security and hardening'],['addy security and hardening'],'source-pattern-imported-as','Production security skill is integrated as an owned harness capability.','Imported guidance remains subordinate to kernel and hard policy.',0.90),
 ('agent-skills',['source driven development'],['addy source driven development'],'source-pattern-imported-as','Source-driven implementation guidance is preserved as a focused capability.','Does not replace repository-specific verification.',0.90),
 ('skills',['codebase design'],['matt codebase design'],'source-pattern-imported-as','Deep-module design vocabulary is integrated as a focused design skill.','Does not become routing or execution authority.',0.90),
 ('skills',['domain modeling'],['matt domain modeling'],'source-pattern-imported-as','Domain-modeling practice is integrated as a focused architecture skill.','No automatic architecture decision authority.',0.90),
 ('LifeOS',['FirstPrinciples','First Principles'],['lifeos first principles'],'source-pattern-imported-as','First-principles reasoning is integrated as a specialist reasoning capability.','Reasoning output requires evidence and verification.',0.92),
 ('LifeOS',['SystemsThinking','Systems Thinking'],['lifeos systems thinking'],'source-pattern-imported-as','Systems-thinking workflows are integrated as a specialist capability.','Does not replace incident-level verification.',0.92),
 ('LifeOS',['RootCauseAnalysis','Root Cause Analysis'],['lifeos root cause analysis'],'source-pattern-imported-as','Root-cause methods are integrated as a focused diagnostic capability.','Does not substitute causal hypotheses for tested fixes.',0.92),
 ('LifeOS',['World Threat Model','WorldThreatModel'],['lifeos world threat model'],'source-pattern-imported-as','Long-horizon threat analysis is integrated as a specialist skill.','Outputs remain scenario analysis, not forecasts or permission decisions.',0.90),
 ('hack-your-agent',['prompt injection','agent'],['security lab hack agent systems'],'defensive-pattern-informed-by','Agent attack surfaces inform the manual defensive red-team lane.','No unauthorized exploitation or automatic adversarial execution.',0.84),
]
accepted=[]; ref_nodes={}
for i,(sr,st,tt,rel,rat,bound,conf) in enumerate(curated,1):
    sid,sa=find_best(sr,st); tid,ta=find_best('mellonelay-superpowers-full-harness',tt)
    ref_nodes[sid]={'id':sid,'repo':sr,'label':sa.get('label'),'source_file':sa.get('source_file'),'source_location':sa.get('source_location')}
    ref_nodes[tid]={'id':tid,'repo':'mellonelay-superpowers-full-harness','label':ta.get('label'),'source_file':ta.get('source_file'),'source_location':ta.get('source_location')}
    accepted.append({'edge_id':f'INT-{i:03d}','source':sid,'target':tid,'source_repo':sr,'target_repo':'mellonelay-superpowers-full-harness','relation':rel,'rationale':rat,'transfer_boundary':bound,'confidence':conf,'status':'accepted','authoritative':True,'evidence_refs':[{'repo':sr,'path':sa.get('source_file'),'location':sa.get('source_location'),'node_id':sid},{'repo':'mellonelay-superpowers-full-harness','path':ta.get('source_file'),'location':ta.get('source_location'),'node_id':tid}],'reviewer':'architecture-evidence-program/phase3','decision_ref':f'work/observatory-vnext/phase3/INTEGRATION_EDGE_REGISTER.md#int-{i:03d}'})
proposed=[]
for i,c in enumerate(concepts[:300],1):
    if 'mellonelay-superpowers-full-harness' not in c['repositories']: continue
    for sr in c['repositories']:
        if sr=='mellonelay-superpowers-full-harness': continue
        sid=c['nodes'][sr][0]; tid=c['nodes']['mellonelay-superpowers-full-harness'][0]
        if any(e['source']==sid and e['target']==tid for e in accepted): continue
        proposed.append({'edge_id':f'PROP-{i:04d}-{normalize(sr).replace(" ","-")}','source':sid,'target':tid,'source_repo':sr,'target_repo':'mellonelay-superpowers-full-harness','relation':'possible-concept-analogue','rationale':f'Normalized label overlap: {c["normalized_label"]}','transfer_boundary':'Unreviewed lexical overlap; no authority or implementation implication.','confidence':0.35,'status':'proposed','authoritative':False,'evidence_refs':[],'reviewer':None,'decision_ref':None})
        if len(proposed)>=200: break
    if len(proposed)>=200: break
integration={'directed':True,'multigraph':False,'graph':{'name':'observatory-vnext-cross-repository-integration-layer','generated_at':NOW,'base_graph':'graphs/cross-repo-graph.json','note':'Explicit reviewed integration edges layered over the namespaced union.'},'nodes':list(ref_nodes.values()),'links':accepted+proposed}
dump(P3/'integration-graph.json',integration)
schema={'$schema':'https://json-schema.org/draft/2020-12/schema','title':'Cross Repository Integration Edge','type':'object','additionalProperties':False,'required':['edge_id','source','target','source_repo','target_repo','relation','rationale','transfer_boundary','confidence','status','authoritative','evidence_refs'],'properties':{'edge_id':{'type':'string','minLength':1},'source':{'type':'string','minLength':1},'target':{'type':'string','minLength':1},'source_repo':{'type':'string','minLength':1},'target_repo':{'type':'string','minLength':1},'relation':{'type':'string','minLength':1},'rationale':{'type':'string','minLength':1},'transfer_boundary':{'type':'string','minLength':1},'confidence':{'type':'number','minimum':0,'maximum':1},'status':{'enum':['proposed','accepted','rejected','deferred']},'authoritative':{'type':'boolean'},'evidence_refs':{'type':'array','items':{'type':'object'}},'reviewer':{'type':['string','null']},'decision_ref':{'type':['string','null']}},'allOf':[{'if':{'properties':{'authoritative':{'const':True}}},'then':{'properties':{'status':{'const':'accepted'},'evidence_refs':{'minItems':2}},'required':['reviewer','decision_ref']}}]}
dump(P3/'integration-edge.schema.json',schema)
md=['# Integration Edge Register','','The base merged graph is a namespaced union. Only edges listed as **accepted** below are reviewed architecture mappings. Proposed lexical overlaps are non-authoritative.','']
for e in accepted:
    md += [f"## {e['edge_id']} — `{e['relation']}`",'',f"- Source: `{e['source_repo']}::{e['source']}` — `{e['evidence_refs'][0]['path']}`",f"- Target: `{e['target_repo']}::{e['target']}` — `{e['evidence_refs'][1]['path']}`",f"- Confidence: {e['confidence']:.2f}",f"- Rationale: {e['rationale']}",f"- Transfer boundary: {e['transfer_boundary']}",'']
(P3/'INTEGRATION_EDGE_REGISTER.md').write_text('\n'.join(md)+'\n')
checks={'accepted_edges_present':len(accepted)>=10,'accepted_edges_have_two_evidence_refs':all(len(e['evidence_refs'])>=2 for e in accepted),'accepted_edges_reviewed':all(e['reviewer'] and e['decision_ref'] for e in accepted),'no_proposed_authoritative':all(not e['authoritative'] for e in proposed),'cross_repo_only':all(e['source_repo']!=e['target_repo'] for e in accepted+proposed),'base_union_not_misclassified':summary['merged_graph']['literal_cross_repository_edges']==0}
dump(P3/'PHASE3_VERIFICATION.json',{'generated_at':NOW,'accepted_edges':len(accepted),'proposed_edges':len(proposed),'checks':checks,'passed':all(checks.values())})
if not all(checks.values()): raise SystemExit('Phase 3 verification failed')
print(json.dumps({'accepted_edges':len(accepted),'proposed_edges':len(proposed),'checks':checks},indent=2))
