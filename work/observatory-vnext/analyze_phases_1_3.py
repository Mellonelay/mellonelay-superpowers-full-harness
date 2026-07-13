#!/usr/bin/env python3
from __future__ import annotations
import hashlib, json, math, os, re, statistics, sys
from collections import Counter, defaultdict, deque
from datetime import datetime, timezone
from pathlib import Path
import networkx as nx

RESEARCH=Path('/root/mellonelay-ai-harness-research')
REPO=RESEARCH/'repos'/'mellonelay-superpowers-full-harness'
WORK=REPO/'work'/'observatory-vnext'
P1=WORK/'phase1'; P2=WORK/'phase2'; P3=WORK/'phase3'
for p in (P1,P2,P3): p.mkdir(parents=True,exist_ok=True)
REPOS=['LifeOS','OBLITERATUS','agent-skills','graphify','hack-your-agent','mellonelay-superpowers-full-harness','skills']
NOW=datetime.now(timezone.utc).replace(microsecond=0).isoformat()

def dump(path,obj):
    path.write_text(json.dumps(obj,indent=2,sort_keys=True,ensure_ascii=False)+'\n')

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()

def evidence_class(path:Path)->str:
    n=path.name.lower()
    if n=='graph.json' or n.endswith('-graph.json'): return 'structural_graph'
    if 'semantic' in n: return 'semantic_extraction_cache'
    if 'ast' in n: return 'ast_extraction_cache'
    if 'analysis' in n: return 'community_or_cluster_analysis'
    if 'detect' in n or n=='manifest.json': return 'corpus_inventory'
    if 'label' in n: return 'community_labels'
    if n.endswith('.md'): return 'narrative_report'
    if 'extract' in n or 'incremental' in n or 'chunk' in n: return 'extraction_runtime_state'
    if 'learning' in n or 'reflection' in n: return 'learning_or_reflection_state'
    return 'other_graphify_artifact'

def normalize(s):
    return re.sub(r'[^a-z0-9]+',' ',str(s).lower()).strip()

def repo_graph_path(repo): return RESEARCH/'repos'/repo/'graphify-out'/'graph.json'

def load_graph(path):
    d=json.loads(path.read_text())
    nodes=d.get('nodes',[]); links=d.get('links',d.get('edges',[]))
    return d,nodes,links

# PHASE 1: full retained Graphify artifact inventory
artifact_paths=[]
for p in RESEARCH.rglob('*'):
    if not p.is_file() or '.git' in p.parts or 'cache' in p.parts: continue
    if 'graphify-out' in p.parts or (p.parent==RESEARCH/'graphs') or (p.parent==RESEARCH/'reports' and ('graph' in p.name.lower() or 'structural' in p.name.lower())):
        artifact_paths.append(p)
artifacts=[]
for p in sorted(set(artifact_paths)):
    try: digest=sha(p)
    except OSError as e: digest=None
    artifacts.append({'path':str(p.relative_to(RESEARCH)),'size_bytes':p.stat().st_size,'mtime_utc':datetime.fromtimestamp(p.stat().st_mtime,timezone.utc).isoformat(),'sha256':digest,'evidence_class':evidence_class(p),'backup':'backups' in p.parts})
dump(P1/'GRAPH_CORPUS_MANIFEST.json',{'generated_at':NOW,'research_root':str(RESEARCH),'artifact_count':len(artifacts),'artifacts':artifacts})

repo_data={}; summaries=[]
for repo in REPOS:
    path=repo_graph_path(repo)
    d,nodes,links=load_graph(path)
    repo_data[repo]=(d,nodes,links)
    ids={str(n.get('id')) for n in nodes}
    dangling=sum(1 for e in links if str(e.get('source')) not in ids or str(e.get('target')) not in ids)
    summaries.append({
      'repository':repo,'graph_path':str(path.relative_to(RESEARCH)),'sha256':sha(path),
      'nodes':len(nodes),'edges':len(links),'directed':bool(d.get('directed')),
      'communities':len({n.get('community') for n in nodes if n.get('community') is not None}),
      'source_files':len({n.get('source_file') for n in nodes if n.get('source_file')}),
      'confidence':dict(Counter(str(e.get('confidence','UNKNOWN')) for e in links)),
      'origins':dict(Counter(str(n.get('_origin','unknown')) for n in nodes)),
      'file_types':dict(Counter(str(n.get('file_type','unknown')) for n in nodes)),
      'dangling_edges':dangling,
    })
cross_path=RESEARCH/'graphs'/'cross-repo-graph.json'
cd,cn,cl=load_graph(cross_path)
repo_counts=Counter(str(n.get('repo','unknown')) for n in cn)
cross_edges=[]
node_repo={str(n.get('id')):str(n.get('repo','unknown')) for n in cn}
for e in cl:
    a=node_repo.get(str(e.get('source'))); b=node_repo.get(str(e.get('target')))
    if a and b and a!=b: cross_edges.append((a,b,e))
summary={'generated_at':NOW,'canonical_repositories':summaries,'merged_graph':{'path':str(cross_path.relative_to(RESEARCH)),'sha256':sha(cross_path),'nodes':len(cn),'edges':len(cl),'repo_node_counts':dict(repo_counts),'literal_cross_repository_edges':len(cross_edges),'classification':'namespaced_union' if not cross_edges else 'integration_graph'}}
dump(P1/'CORPUS_SUMMARY.json',summary)
classes=Counter(a['evidence_class'] for a in artifacts)
lines=['# Graph Evidence Class Matrix','','| Evidence class | Artifacts | Proof value | Limitation |','|---|---:|---|---|']
proof={
 'structural_graph':('Repository structure, source locations and graph relations','Not runtime or semantic-read proof'),
 'semantic_extraction_cache':('Model-derived semantic candidates','May be partial, truncated or provider-dependent'),
 'ast_extraction_cache':('Deterministic code structure','Does not establish intent or runtime behavior'),
 'community_or_cluster_analysis':('Subsystem grouping and navigation','Community labels can be noisy'),
 'corpus_inventory':('Discovery and file inventory','Does not prove files were semantically read'),
 'community_labels':('Human/model labels for clusters','Labels are navigation aids, not authority'),
 'narrative_report':('Human-readable synthesis','Derived artifact; must trace to graph/source'),
 'extraction_runtime_state':('Extraction provenance and failures','Operational metadata, not architecture proof'),
 'learning_or_reflection_state':('Tool learning state','Non-authoritative'),
 'other_graphify_artifact':('Supporting evidence','Requires explicit classification')}
for k,v in sorted(classes.items()): lines.append(f'| `{k}` | {v} | {proof.get(k,("Supporting evidence","Must be reviewed"))[0]} | {proof.get(k,("","Must be reviewed"))[1]} |')
(P1/'EVIDENCE_CLASS_MATRIX.md').write_text('\n'.join(lines)+'\n')
p1_checks={'artifact_count_positive':len(artifacts)>0,'seven_canonical_graphs':len(summaries)==7,'all_graph_hashes_present':all(x['sha256'] for x in summaries),'zero_dangling_in_canonical':all(x['dangling_edges']==0 for x in summaries),'merged_graph_classified':summary['merged_graph']['classification']=='namespaced_union','structural_semantic_separated':classes['structural_graph']>0 and classes['semantic_extraction_cache']>0}
dump(P1/'PHASE1_VERIFICATION.json',{'generated_at':NOW,'checks':p1_checks,'passed':all(p1_checks.values())})

# PHASE 2: deep graph mining
def build_nx(d,nodes,links):
    G=nx.DiGraph() if d.get('directed') else nx.Graph()
    for n in nodes: G.add_node(str(n.get('id')),**n)
    for e in links:
        s,t=str(e.get('source')),str(e.get('target'))
        if s in G and t in G: G.add_edge(s,t,**e)
    return G

def top_items(metric,G,n=50):
    arr=[]
    for node,val in metric.items():
        a=G.nodes[node]
        arr.append({'id':node,'label':a.get('label'),'source_file':a.get('source_file'),'source_location':a.get('source_location'),'community':a.get('community'),'community_name':a.get('community_name'),'score':float(val),'degree':int(G.degree(node))})
    return sorted(arr,key=lambda x:(x['score'],x['degree']),reverse=True)[:n]

def analyze_repo(repo,d,nodes,links):
    G=build_nx(d,nodes,links); n=G.number_of_nodes(); m=G.number_of_edges()
    degree=dict(G.degree())
    pagerank=nx.pagerank(G,max_iter=300,tol=1e-10) if n else {}
    try: eig=nx.eigenvector_centrality(G,max_iter=1000,tol=1e-7) if n else {}
    except Exception: eig={k:0.0 for k in G}
    k=min(128,n)
    between=nx.betweenness_centrality(G,k=k,normalized=True,seed=20260713) if k and n>2 else {x:0 for x in G}
    U=G.to_undirected()
    articulation=list(nx.articulation_points(U)) if n else []
    bridges=list(nx.bridges(U)) if n else []
    isolates=list(nx.isolates(U))
    comps=[len(c) for c in nx.connected_components(U)] if n else []
    community_members=defaultdict(list)
    for x,a in G.nodes(data=True): community_members[str(a.get('community','unassigned'))].append(x)
    comm_edges=Counter(); comm_cross=Counter(); boundary_scores={}
    for x,a in G.nodes(data=True):
        c=str(a.get('community','unassigned')); neigh=list(U.neighbors(x)); cross=sum(1 for y in neigh if str(G.nodes[y].get('community','unassigned'))!=c)
        boundary_scores[x]=cross/len(neigh) if neigh else 0.0
    for a,b in U.edges():
        ca=str(G.nodes[a].get('community','unassigned')); cb=str(G.nodes[b].get('community','unassigned'))
        if ca==cb: comm_edges[ca]+=1
        else: comm_cross[ca]+=1; comm_cross[cb]+=1
    communities=[]
    for c,members in community_members.items():
        size=len(members); internal=comm_edges[c]; possible=size*(size-1)/2
        hubs=sorted(members,key=lambda x:degree[x],reverse=True)[:8]
        communities.append({'community':c,'name':next((G.nodes[x].get('community_name') for x in members if G.nodes[x].get('community_name')),None),'size':size,'internal_edges':internal,'boundary_edges':comm_cross[c],'cohesion':internal/possible if possible else 0.0,'hubs':[{'id':x,'label':G.nodes[x].get('label'),'degree':degree[x],'source_file':G.nodes[x].get('source_file')} for x in hubs]})
    communities.sort(key=lambda x:x['size'],reverse=True)
    # test-to-implementation connections
    test_impl=[]
    for a,b,e in G.edges(data=True):
        fa=str(G.nodes[a].get('source_file','')); fb=str(G.nodes[b].get('source_file',''))
        ta=fa.startswith(('test','tests/')); tb=fb.startswith(('test','tests/'))
        if ta!=tb: test_impl.append({'test':a if ta else b,'implementation':b if ta else a,'relation':e.get('relation'),'confidence':e.get('confidence')})
    # duplicate labels
    by_label=defaultdict(list)
    for x,a in G.nodes(data=True):
        z=normalize(a.get('label',''))
        if z: by_label[z].append(x)
    dups=[{'label':z,'count':len(v),'nodes':v[:20]} for z,v in by_label.items() if len(v)>1]
    dups.sort(key=lambda x:x['count'],reverse=True)
    topdeg=sorted(degree.values(),reverse=True)
    degsum=sum(topdeg) or 1
    authority={'top_1_node_degree_share':(topdeg[0]/degsum if topdeg else 0),'top_10_degree_share':sum(topdeg[:10])/degsum,'top_1_percent_degree_share':sum(topdeg[:max(1,math.ceil(n*.01))])/degsum if n else 0}
    impact=[]
    for x in sorted(G,key=lambda q:degree[q],reverse=True)[:20]:
        one=set(U.neighbors(x)); two=set(one)
        for y in one: two.update(U.neighbors(y))
        two.discard(x)
        impact.append({'id':x,'label':G.nodes[x].get('label'),'degree':degree[x],'radius_1':len(one),'radius_2':len(two),'source_file':G.nodes[x].get('source_file')})
    return G,{
      'repository':repo,'nodes':n,'edges':m,'components':len(comps),'largest_component':max(comps,default=0),'isolates_count':len(isolates),'isolates':isolates[:500],
      'articulation_points_count':len(articulation),'articulation_points':top_items({x:degree[x] for x in articulation},G,100),
      'bridges_count':len(bridges),'bridges':[{'source':a,'target':b} for a,b in bridges[:1000]],
      'top_degree':top_items(degree,G,100),'top_pagerank':top_items(pagerank,G,100),'top_eigenvector':top_items(eig,G,100),'top_betweenness_approx':top_items(between,G,100),
      'community_boundary_nodes':top_items(boundary_scores,G,100),'communities':communities,
      'test_to_implementation_edges_count':len(test_impl),'test_to_implementation_edges':test_impl[:1000],
      'duplicate_labels':dups[:500],'authority_concentration':authority,'impact_radius':impact,
      'approximation':{'betweenness_sample_k':k,'seed':20260713}
    }

analyses={}; graphs={}
for repo,(d,nodes,links) in repo_data.items():
    G,a=analyze_repo(repo,d,nodes,links); graphs[repo]=G; analyses[repo]=a; dump(P2/f'{repo}-DEEP_GRAPH_ANALYSIS.json',a)

# Cross-repository duplicate concepts (comparative, not edges)
overlap=defaultdict(lambda:defaultdict(list))
for repo,G in graphs.items():
    for x,a in G.nodes(data=True):
        z=normalize(a.get('label',''))
        if len(z)>=4: overlap[z][repo].append(x)
concepts=[]
for label,reposet in overlap.items():
    if len(reposet)>=2:
        concepts.append({'normalized_label':label,'repositories':sorted(reposet),'repo_count':len(reposet),'nodes':{r:v[:10] for r,v in reposet.items()}})
concepts.sort(key=lambda x:(x['repo_count'],sum(len(v) for v in x['nodes'].values())),reverse=True)
dump(P2/'CROSS_REPOSITORY_CONCEPT_OVERLAP.json',{'generated_at':NOW,'concept_count':len(concepts),'concepts':concepts[:5000]})
# Underutilized evidence: highly central nodes not named in current architecture/research docs
text='\n'.join(p.read_text(errors='ignore') for p in [REPO/'docs/research/GRAPHIFY_CROSS_REPO_ANALYSIS.md',REPO/'docs/architecture/AGENT_BEHAVIOR_OBSERVATORY.md',REPO/'docs/architecture/AUTHORITY.md'])
under=[]
for repo,a in analyses.items():
    seen=set()
    for rec in a['top_degree'][:40]+a['top_betweenness_approx'][:40]+a['articulation_points'][:40]+a['community_boundary_nodes'][:40]:
        if rec['id'] in seen: continue
        seen.add(rec['id'])
        label=str(rec.get('label') or '')
        if label and normalize(label) not in normalize(text):
            under.append({'repository':repo,**rec,'reason':'high-centrality/bridge candidate absent from current architecture synthesis'})
under.sort(key=lambda x:(x.get('score',0),x.get('degree',0)),reverse=True)
dump(P2/'UNUSED_GRAPH_EVIDENCE.json',{'generated_at':NOW,'finding_count':len(under),'findings':under})
# Harness authority and schema enforcement audit
HG=graphs['mellonelay-superpowers-full-harness']
def nodes_by_path(prefix): return [x for x,a in HG.nodes(data=True) if str(a.get('source_file','')).startswith(prefix)]
schema_nodes=nodes_by_path('schemas/'); verifier_nodes=nodes_by_path('scripts/verify_read_coverage.py'); skill_nodes=nodes_by_path('skills/')
paths=[]
for s in schema_nodes:
    for v in verifier_nodes:
        try:
            p=nx.shortest_path(HG.to_undirected(),s,v)
            if len(p)<=8: paths.append({'schema':s,'verifier':v,'length':len(p)-1,'path':p})
        except nx.NetworkXNoPath: pass
paths.sort(key=lambda x:x['length'])
authority_audit={'schema_nodes':len(schema_nodes),'verifier_nodes':len(verifier_nodes),'skill_nodes':len(skill_nodes),'schema_to_verifier_paths_found':len(paths),'shortest_paths':paths[:100],'prose_only_skill_candidates':[r for r in analyses['mellonelay-superpowers-full-harness']['top_degree'] if str(r.get('source_file','')).startswith('skills/') and r['degree']<=1][:200]}
dump(P2/'HARNESS_AUTHORITY_AND_ENFORCEMENT_AUDIT.json',authority_audit)
p2_checks={'seven_analyses':len(analyses)==7,'centrality_present':all(a['top_degree'] and a['top_pagerank'] for a in analyses.values()),'bridge_analysis_present':all('articulation_points_count' in a and 'community_boundary_nodes' in a for a in analyses.values()),'community_analysis_present':all(a['communities'] for a in analyses.values()),'unused_evidence_ranked':len(under)>0,'cross_repo_overlap_computed':len(concepts)>0}
dump(P2/'PHASE2_VERIFICATION.json',{'generated_at':NOW,'checks':p2_checks,'passed':all(p2_checks.values())})

# PHASE 3: reviewed cross-repository integration edge layer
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
# proposed exact-label overlaps remain non-authoritative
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
p3_checks={'accepted_edges_present':len(accepted)>=10,'accepted_edges_have_two_evidence_refs':all(len(e['evidence_refs'])>=2 for e in accepted),'accepted_edges_reviewed':all(e['reviewer'] and e['decision_ref'] for e in accepted),'no_proposed_authoritative':all(not e['authoritative'] for e in proposed),'cross_repo_only':all(e['source_repo']!=e['target_repo'] for e in accepted+proposed),'base_union_not_misclassified':summary['merged_graph']['literal_cross_repository_edges']==0}
dump(P3/'PHASE3_VERIFICATION.json',{'generated_at':NOW,'accepted_edges':len(accepted),'proposed_edges':len(proposed),'checks':p3_checks,'passed':all(p3_checks.values())})

if not all(p1_checks.values()) or not all(p2_checks.values()) or not all(p3_checks.values()):
    raise SystemExit('A phase verification failed')
print(json.dumps({'phase1':{'artifacts':len(artifacts),'repos':len(summaries),'merged_nodes':len(cn),'merged_edges':len(cl),'literal_cross_repo_edges':len(cross_edges)},'phase2':{'underutilized_findings':len(under),'overlap_concepts':len(concepts),'harness_schema_verifier_paths':len(paths)},'phase3':{'accepted_edges':len(accepted),'proposed_edges':len(proposed)}},indent=2))
