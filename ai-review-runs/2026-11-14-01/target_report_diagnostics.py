"""Describe fixed development regressions from saved output; no search imports."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
ROOT=Path(__file__).resolve().parent
CASES={'AD004':('AC006','EV0021'),'AD037':('AC020','EV0077'),'AD040':('AC024','EV0093'),
       'AD043':('AC021','EV0083'),'AD054':('AC030','EV0117'),'AD066':('AC036','EV0142')}
def read(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def analyze(folder):
    rows={r['task_id']:r for r in [json.loads(line) for line in (folder/'paired-results.jsonl').read_text(encoding='utf8').splitlines()]}
    details={r['task_id']:r for r in read(folder/'evidence-audit.json')['details']}
    out=[]
    for task,(doc,ref) in CASES.items():
        r=rows[task];d=details[task];exp=r['improved'].get('candidate_explanations',{}).get(doc,{})
        used=[u for u in d.get('used_evidence',[]) if u['doc_id']==doc and ref in u.get('matched_evidence_ids',[])]
        out.append({'task_id':task,'query':r['query'],'doc_id':doc,'reference_id':ref,
                    'ranks':{a:r[a]['rank'] for a in ('body','metadata','improved')},
                    'query_constraints':exp.get('query_constraints'),'reference_used':bool(used),
                    'used_reference_checks':used,'target_evidence':exp.get('target_evidence'),
                    'wrong_business_evidence':[u for u in d.get('used_evidence',[]) if u['status']=='wrong_target']})
    return {'files':{n:sha(folder/n) for n in ('paired-results.jsonl','evidence-audit.json')},'cases':out}
def main():
    seal=read(ROOT/'code-manifest.json');old=ROOT.parent/'2026-11-13-02/reports/holdout-01'
    new=ROOT/seal['development_run']
    result={'created_at_utc':datetime.now(timezone.utc).isoformat(),'service_calls':0,'search_calls':0,'score_calls':0,
            'scope':'Six predeclared development task/reference cases only. A used reference may still have wrong state/scope/fit; omitted is not success. Unavailable diagnostics are preserved.',
            'before':analyze(old),'after':analyze(new)}
    with (ROOT/'reports/development-target-report-cases.json').open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
    print({'cases':len(CASES),'search_calls':0})
if __name__=='__main__':main()
