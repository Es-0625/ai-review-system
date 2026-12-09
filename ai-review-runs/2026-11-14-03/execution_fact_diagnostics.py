"""Compare saved fixed development cases; never import service or scoring code."""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
import hashlib, json
ROOT=Path(__file__).resolve().parent
TARGETS=('AH006','AH025','AH027','AH028')
FACTS=[('AH004','AG027','ER105'),('AH013','AG027','ER105'),('AH025','AG013','ER052'),
       ('AH034','AG014','ER056'),('AH034','AG019','ER074'),('AH037','AG016','ER061'),
       ('AH037','AG018','ER071'),('AH050','AG002','ER008'),('AH057','AG011','ER044'),
       ('AH069','AG015','ER057'),('AH019','AG021','ER081'),('AH072','AG003','ER009')]
def read(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def analyze(folder,catalog,focus):
    rows={r['task_id']:r for r in (json.loads(line) for line in (folder/'paired-results.jsonl').read_text(encoding='utf8').splitlines())}
    details={r['task_id']:r for r in read(folder/'evidence-audit.json')['details']}
    targets=[]
    for task in TARGETS:
        row=rows[task];exps=row['improved']['candidate_explanations'];used=details[task].get('used_evidence',[])
        targets.append({'task_id':task,'query':row['query'],'expected_business_id':focus[task]['business_id'],
                        'constraints':next(iter(exps.values()))['query_constraints'],
                        'business_counts':dict(Counter(u['status'] for u in used)),
                        'gold':row['accepted_document_ids'],'used_evidence':used,
                        'ranks':{arm:row[arm]['rank'] for arm in ('body','metadata','improved')}})
    facts=[]
    for index,(task,doc,evidence) in enumerate(FACTS):
        ref=catalog[evidence];assert ref['doc_id']==doc
        row=rows[task];exp=row['improved'].get('candidate_explanations',{}).get(doc,{})
        used=[u for u in details[task].get('used_evidence',[]) if u['doc_id']==doc and evidence in u.get('matched_evidence_ids',[])]
        states=sorted({s for u in used for s in u.get('declared_states',[])})
        facts.append({'task_id':task,'doc_id':doc,'evidence_id':evidence,
                      'cohort':'previous_official_mismatch' if index<10 else 'previous_scope_gated_supplement',
                      'query':row['query'],'source_reference':ref,'is_gold_document':doc in row['accepted_document_ids'],
                      'reference_used':bool(used),'declared_states_for_reference':states,
                      'declared_state_matches_source':bool(states) and states==[ref['state']],
                      'used_reference_checks':used,'constraints':exp.get('query_constraints'),
                      'target_evidence':exp.get('target_evidence'),
                      'ranks':{arm:row[arm]['rank'] for arm in ('body','metadata','improved')}})
    return {'source_sha256':{n:sha(folder/n) for n in ('paired-results.jsonl','evidence-audit.json')},
            'target_cases':targets,'fact_cases':facts,
            'limited_counts':{'fixed_target_wrong_business_observations':sum(t['business_counts'].get('wrong_target',0) for t in targets),
                              'fact_reference_used':sum(f['reference_used'] for f in facts),
                              'fact_declared_state_matches_source':sum(f['declared_state_matches_source'] for f in facts)}}
def main():
    seal=read(ROOT/'code-manifest.json')
    catalog={r['evidence_id']:r for r in read(ROOT/'dev/annotations/evidence-catalog.json')['entries']}
    focus={r['task_id']:r for r in read(ROOT/'dev/annotations/task-focus.json')['rows']}
    out={'created_at_utc':datetime.now(timezone.utc).isoformat(),'service_calls':0,'search_calls':0,'score_calls':0,
         'scope':'Four fixed target questions and twelve question/reference occurrences. Declared source-state comparison does not override official business/scope/state/fit validation, and includes repeated source ER105.',
         'annotation_sha256':{n:sha(ROOT/'dev/annotations'/n) for n in ('evidence-catalog.json','task-focus.json')},
         'before':analyze(ROOT.parent/'2026-11-14-02/reports/holdout-01',catalog,focus),
         'after':analyze(ROOT/seal['development_run'],catalog,focus)}
    with (ROOT/'reports/development-fixed-case-diagnostics.json').open('x',encoding='utf8') as stream:
        json.dump(out,stream,ensure_ascii=False,indent=2)
    print({side:out[side]['limited_counts'] for side in ('before','after')})
if __name__=='__main__':main()
