from pathlib import Path
import json, sys, traceback
from contextlib import redirect_stdout
D=Path(__file__).resolve().parent
R=D.parents[1]
which=sys.argv[1]
S=R if which=='candidate' else R.parent/'2026-11-18-04'
sys.path.insert(0,str(S/'service'))
from doc_service.search_intent import query_constraints, target_evidence, scoped_state_fit
from doc_service import body_approval
def save(n,v):
    with (D/n).open('x',encoding='utf8') as f: json.dump(v,f,ensure_ascii=False,indent=2)
rows=[]
for c in json.loads((D/'probe-inputs-02.json').read_text(encoding='utf8')):
    try:
        req=query_constraints(c['query'])
        ev=target_evidence(req,c['body']); fit=scoped_state_fit(req,c['body'],ev)
        count=len(ev['observations'])
        parsed=body_approval.requested_approval_operation(req) if which=='candidate' else None
        row={'id':c['id'],'status':fit['status'],'count':count,'expected':c['expected'],'expected_count':c['count'],
             'meets_expectation':fit['status']==c['expected'] and (c['count'] is None or c['count']==count),
             'operation':parsed,'request':req,'raw_evidence':ev,'fit':fit}
    except Exception:
        row={'id':c['id'],'meets_expectation':False,'error':traceback.format_exc()}
    rows.append(row)
save(which+'-raw-02.json',rows)
with (D/(which+'-stdout-02.txt')).open('x',encoding='utf8') as log:
    for r in rows:
        s=f"{r['id']}: {r.get('status')} [{r.get('count')}] expected {r.get('expected')} [{r.get('expected_count')}] meets={r['meets_expectation']}"
        print(s); print(s,file=log)

