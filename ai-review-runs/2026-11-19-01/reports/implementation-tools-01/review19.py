import json,sys,hashlib
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'service'))
from doc_service.dispatcher import Service
from doc_service.search import rebuild
stage=Path(sys.argv[1])
old=json.loads(Path('reports/spec-service-preflight-02/recheck-result.json').read_text('utf8'))
svc=Service(Path('current-dev/bundle/assets'),stage/'spec19-state',search_mode='improved')
rows=[]
for i,r in enumerate(old['rows']):
 text=r['body']
 doc={'owner_id':'P01','doc_id':'case','state':'ready','version':1,'created_at':svc.repo.now(),'original_sha256':hashlib.sha256(text.encode()).hexdigest(),'size_bytes':len(text.encode()),'text':text,'metadata':{'title':'','category':'','summary':'','tags':[]}}
 svc.repo.put('documents','P01','case',doc);rebuild(svc,doc)
 req={'request_id':'probe-'+str(i),'op':'search','token':'synthetic-P01-token','args':{'query':r['query'],'limit':20}}
 resp=svc.dispatch(req);assert resp['ok']
 actual=bool(resp['data']['results'])
 rows.append(dict(case=r['case'],expected=r['expected_public'],actual=actual,matched=actual==r['expected_public'],request=req,body=text,response=resp))
with (stage/'spec19-actual.json').open('x',encoding='utf8') as fp:json.dump(rows,fp,ensure_ascii=False,indent=1)
print(len(rows),[r['case'] for r in rows if not r['matched']])

