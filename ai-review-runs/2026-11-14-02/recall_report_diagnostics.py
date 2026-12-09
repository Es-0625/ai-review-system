"""Read preserved development results only; no service, score, or search imports."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json
ROOT=Path(__file__).resolve().parent
CASES={
    'AF004': [('AE003','EV14-006'),('AE003','EV14-007')],
    'AF016': [('AE011','EV14-028')],
    'AF024': [('AE010','EV14-027')],
    'AF026': [('AE016','EV14-042'),('AE017','EV14-045')],
    'AF028': [('AE017','EV14-046')],
    'AF038': [('AE024','EV14-063')],
    'AF064': [('AE032','EV14-088'),('AE033','EV14-090'),('AE033','EV14-091'),('AE034','EV14-093')],
}
def read(p): return json.loads(p.read_text(encoding='utf8'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def analyze(folder):
    rows={r['task_id']:r for r in (json.loads(line) for line in (folder/'paired-results.jsonl').read_text(encoding='utf8').splitlines())}
    details={r['task_id']:r for r in read(folder/'evidence-audit.json')['details']}
    out=[]
    for task,refs in CASES.items():
        row=rows[task];detail=details[task]
        for doc,ref in refs:
            exp=row['improved'].get('candidate_explanations',{}).get(doc,{})
            used=[u for u in detail.get('used_evidence',[]) if u['doc_id']==doc and ref in u.get('matched_evidence_ids',[])]
            out.append({'task_id':task,'query':row['query'],'doc_id':doc,'evidence_id':ref,
                        'is_gold_document':doc in row['accepted_document_ids'],
                        'reference_used':bool(used),'used_reference_checks':used,
                        'constraints':exp.get('query_constraints'),'target_evidence':exp.get('target_evidence'),
                        'all_used_in_this_document':[u for u in detail.get('used_evidence',[]) if u['doc_id']==doc],
                        'ranks':{arm:row[arm]['rank'] for arm in ('body','metadata','improved')}})
    return {'source_sha256':{n:sha(folder/n) for n in ('paired-results.jsonl','evidence-audit.json')},'cases':out}
def main():
    seal=read(ROOT/'code-manifest.json')
    result={'created_at_utc':datetime.now(timezone.utc).isoformat(),'service_calls':0,'search_calls':0,'score_calls':0,
            'scope':'Seven fixed development questions and twelve question/reference pairs. Gold and non-gold observations, source/business verification, state, scope, fit and absence remain separate.',
            'before':analyze(ROOT.parent/'2026-11-14-01/reports/holdout-01'),
            'after':analyze(ROOT/seal['development_run'])}
    with (ROOT/'reports/development-regression-cases.json').open('x',encoding='utf8') as stream:
        json.dump(result,stream,ensure_ascii=False,indent=2)
    print({'questions':len(CASES),'reference_pairs':sum(map(len,CASES.values())),'search_calls':0})
if __name__=='__main__':main()
