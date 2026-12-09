from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[2]; OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'service'))
from closure_artifacts import code_files,inventory,sha,load,write
from doc_service.dispatcher import Service
from doc_service.search import rebuild,explain
from doc_service.declared_work import record
from doc_service.document_events import occurrences
from doc_service.document_request import demand
from dataclasses import asdict
before=inventory(code_files());write(OUT/'source-before.json',before)
assert len(before)==160
assert sha(ROOT/'reports/spec-final-01/review.json')=='321b18535c8730c665d6e2fca6bcc12bde69e81135b48fc8f1e4afc43d0e76e4'
svc=Service(ROOT/'current-dev/bundle/assets',OUT/'synthetic-state',search_mode='improved')
rows=[]
for c in load(OUT/'cases.json'):
 b=c['body'];q=c['query']
 doc={'owner_id':'P01','doc_id':'quality_case','version':1,'state':'ready','text':b,'metadata':{'category':'','title':'','summary':'','tags':[]},'created_at':svc.repo.now(),'original_sha256':hashlib.sha256(b.encode()).hexdigest(),'size_bytes':len(b.encode())}
 svc.repo.put('documents','P01','quality_case',doc);rebuild(svc,doc)
 request={'request_id':c['id'],'op':'search','token':'synthetic-P01-token','args':{'query':q,'limit':20}}
 response=svc.dispatch(request);assert response['ok'],response
 data=response['data'];docparse=record(b)
 events=[asdict(e) for name in docparse.names for e in occurrences(docparse,name)]
 row={**c,'request':request,'response':response,'explanation':explain(q,doc),'parsed_demand':asdict(demand(q)) if demand(q) else None,'parsed_events':events,'passed':bool(data['results'])==c['expected_public']}
 rows.append(row)
 print(c['id'],'passed='+str(row['passed']),'public='+str(len(data['results'])),'conflicts='+str(len(data.get('conflicts',[]))),data['answer_status'])
svc.repo.close()
write(OUT/'actual.json',rows)
after=inventory(code_files());assert after==before
write(OUT/'probe-summary.json',{'actual_normal_api_search_calls':len(rows),'diagnostic_explain_calls':len(rows),'passed':sum(r['passed'] for r in rows),'failed':[r['id'] for r in rows if not r['passed']],'source_count':len(before),'source_unchanged':True,'fresh_semantics_read':False,'full_tests_rerun':False,'formal_development_or_audit_runs':0})
