from pathlib import Path
import sys,json
rev=sys.argv[1]
p=Path
sys.path[:0]=[str(p.cwd().with_name('2026-11-18-'+rev)/'service'),str(p.cwd())]
from signed_record_diagnostics import INSTALLATION,RECORD
from doc_service.search_intent import query_constraints,target_evidence,scoped_state_fit
q=INSTALLATION+' 설치했다고 확인할 수 있나요?'
req=query_constraints(q)
rows=[]
for name,src,expected in [('source-install',RECORD+'.',True),('source-move',RECORD.replace('설치했다는','옮겼다는')+'.',False)]:
 ev=target_evidence(req,src)
 got=any(i.get('observed_state')=='done' for i in ev['observations'])
 rows.append(dict(name=name,query=q,source=src,requirements=req,expected_observed_done=expected,actual_observed_done=got,matched=got==expected,evidence=ev,fit=scoped_state_fit(req,src,ev)))
with p('reports/quality-review-05/inquiry-first-'+rev+'.json').open('x',encoding='utf8') as f:json.dump(rows,f,ensure_ascii=False,indent=2)
print(rev,req['question_mode'],req['question_expression'],[(x['name'],x['matched'],x['actual_observed_done'],x['fit']['status']) for x in rows])

