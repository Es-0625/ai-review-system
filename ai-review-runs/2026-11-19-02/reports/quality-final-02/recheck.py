from pathlib import Path
import hashlib,json,sys
from dataclasses import asdict
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'service'))
from closure_artifacts import code_files,inventory,load,write,sha
from doc_service.dispatcher import Service
from doc_service.search import rebuild,explain
from doc_service.declared_work import record
from doc_service.document_events import occurrences
from doc_service.document_request import demand
before=inventory(code_files());assert len(before)==160;write(OUT/'source-before.json',before)
manifest=ROOT/'reports/implementation-25/source-sha256.json';assert sha(manifest)=='620f3c6825cebbb3c0917cd6844d76ea1eb10db5782db52bb3652e9c13dd49b0'
for r in load(manifest):assert sha(ROOT/r['path'])==r['sha256']==sha(ROOT/'reports/implementation-25/source'/r['path'])
prior=ROOT/'reports/quality-final-01'
for r in load(prior/'held-files.json')['files']:assert sha(Path(r['path']))==r['sha256']
assert sha(OUT/'cases.json')==sha(prior/'cases.json')
svc=Service(ROOT/'current-dev/bundle/assets',OUT/'synthetic-state',search_mode='improved');rows=[]
for c in load(OUT/'cases.json'):
 b=c['body'];q=c['query'];doc={'owner_id':'P01','doc_id':'quality_case','version':1,'state':'ready','text':b,'metadata':{'category':'','title':'','summary':'','tags':[]},'created_at':svc.repo.now(),'original_sha256':hashlib.sha256(b.encode()).hexdigest(),'size_bytes':len(b.encode())}
 svc.repo.put('documents','P01','quality_case',doc);rebuild(svc,doc)
 request={'request_id':c['id'],'op':'search','token':'synthetic-P01-token','args':{'query':q,'limit':20}}
 response=svc.dispatch(request);assert response['ok'];data=response['data'];diagnostic=explain(q,doc);d=record(b)
 passed=bool(data['results'])==c['expected_public']
 if c['id'] in ('QF-C03','QF-C04'):
  passed=passed and data['answer_status']=='ambiguous' and len(data.get('conflicts',[]))==1 and len(diagnostic['conflicts'])==2 and {e['state'] for e in diagnostic['conflicts']}=={'done','not_done'}
 else:passed=passed and data['answer_status']=='supported' and not data.get('conflicts') and not diagnostic.get('conflicts')
 rows.append({**c,'request':request,'response':response,'explanation':diagnostic,'parsed_demand':asdict(demand(q)) if demand(q) else None,'parsed_events':[asdict(e) for n in d.names for e in occurrences(d,n)],'passed':bool(passed)})
 print(c['id'],'passed='+str(bool(passed)),'public='+str(len(data['results'])),'conflict_documents='+str(len(data.get('conflicts',[]))),data['answer_status'])
svc.repo.close();write(OUT/'actual.json',rows)
assert inventory(code_files())==before
for r in load(prior/'held-files.json')['files']:assert sha(Path(r['path']))==r['sha256']
write(OUT/'probe-summary.json',{'normal_api_calls':6,'diagnostic_explain_calls':6,'new_cases':0,'input_and_expectations_exact':True,'source_files':160,'source_unchanged':True,'passed':sum(r['passed'] for r in rows),'failed':[r['id'] for r in rows if not r['passed']],'source_manifest_sha256':sha(manifest),'quality01_held_manifest_sha256':sha(prior/'held-files.json'),'prior_failure13_files_unchanged':True,'fresh_semantics_read':False,'full_test_reruns':0,'formal_development_reruns':0,'actual_audit_calls':0,'final_quality_approval':False})
