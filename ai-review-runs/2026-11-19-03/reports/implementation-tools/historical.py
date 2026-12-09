"""Replay independent synthetic API cases without writing to review artifacts."""
import hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'service'))
from doc_service.dispatcher import Service
from doc_service.search import rebuild
def read(p):return json.loads(Path(p).read_text('utf8'))
out=Path(sys.argv[1])
groups=read('../2026-11-19-02/reports/spec-service-preflight-03/cases.json')
cases=groups['original_cases']+groups['additional_cases']
quality=read('../2026-11-19-02/reports/quality-final-01/cases.json')
cases+=quality
old=read('../2026-11-19-02/reports/spec-service-preflight-01/regression-actual.json')['rows']
svc=Service(Path('current-dev/bundle/assets').resolve(),out/'boundary-state',search_mode='improved')
rows=[]
for i,c in enumerate(cases+old):
 body=c['body']; q=c['query']
 doc={'owner_id':'P01','doc_id':'item','version':1,'state':'ready','text':body,'metadata':{'category':'','title':'','summary':'','tags':[]},'created_at':svc.repo.now(),'original_sha256':hashlib.sha256(body.encode()).hexdigest(),'size_bytes':len(body.encode())}
 svc.repo.put('documents','P01','item',doc);rebuild(svc,doc)
 req={'request_id':str(i),'op':'search','token':'synthetic-P01-token','args':{'query':q,'limit':20}}
 resp=svc.dispatch(req);assert resp['ok'];data=resp['data']
 ev=[e for r in data['results'] for e in r['evidence']]
 equal=not c.get('response') or json.loads(json.dumps(ev))==[e for r in c['response']['data']['results'] for e in r['evidence']]
 if c in quality and not c['expected_public']:
  conflicts=[e for group in data.get('conflicts',[]) for e in group['evidence']]
  covered={e.get('state') for e in conflicts}=={'done','not_done'} and all(body[e['start']:e['end']]==e['quote'] for e in conflicts)
  passed=not data['results'] and bool(data['candidates']) and data['answer_status']=='ambiguous' and covered
 else:
  passed=bool(data['results'])==c['expected_public'] and not data.get('conflicts') and equal
 rows.append({'id':c.get('id',c.get('case')),'query':q,'body':body,'expected':c['expected_public'],'passed':bool(passed),'original_evidence_equal':equal,'request':req,'response':resp})
svc.repo.close()
with (out/'boundary-cases.json').open('x',encoding='utf8') as f:json.dump(rows,f,ensure_ascii=False,indent=1)
for group in (rows[:len(cases)-len(quality)],rows[len(cases)-len(quality):len(cases)],rows[len(cases):]):print(len(group),sum(r['passed'] for r in group),[r['id'] for r in group if not r['passed']])
