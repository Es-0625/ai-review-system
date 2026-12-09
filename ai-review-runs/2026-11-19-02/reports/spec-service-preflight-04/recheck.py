"""Repeat exactly the frozen22 cases on stage23; add no new cases."""
from pathlib import Path
from dataclasses import asdict
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'service'))
from doc_service.dispatcher import Service
from doc_service.search import explain,rebuild
from doc_service.document_request import demand
from doc_service.declared_work import record
def load(p):return json.loads(p.read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):
    with (OUT/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
manifest=ROOT/'reports/implementation-23/source-sha256.json'
assert sha(manifest)=='ab4c348e9772a8cd8285034ef45bf73c2d7f78d02dc76c7f5a78fab76b0f1ff2'
held=load(manifest);binding=[]
for r in held:
    current=sha(ROOT/r['path']);snapshot=sha(ROOT/'reports/implementation-23/source'/r['path'])
    assert current==snapshot==r['sha256']
    binding.append({**r,'current_sha256':current,'snapshot_sha256':snapshot})
save('source-bindings.json',{'manifest_sha256':sha(manifest),'files':binding})
prior_path=ROOT/'reports/spec-service-preflight-03/cases.json';prior=load(prior_path)
cases=prior['original_cases']+prior['additional_cases'];assert len(cases)==22
save('cases.json',{'prior_file':str(prior_path),'prior_sha256':sha(prior_path),'cases':cases,'additional_cases':0})
svc=Service(ROOT/'current-dev/bundle/assets',OUT/'synthetic-state',search_mode='improved');rows=[]
for c in cases:
    b=c['body'];q=c['query'];doc={'owner_id':'P01','doc_id':'spec_case','version':1,'state':'ready','text':b,'metadata':{'category':'','title':'','summary':'','tags':[]},'created_at':svc.repo.now(),'original_sha256':hashlib.sha256(b.encode()).hexdigest(),'size_bytes':len(b.encode())}
    svc.repo.put('documents','P01','spec_case',doc);rebuild(svc,doc)
    request={'request_id':c['id'],'op':'search','token':'synthetic-P01-token','args':{'query':q,'limit':20}}
    response=svc.dispatch(request);assert response['ok']
    d=response['data'];rd=record(b);rq=demand(q);passed=bool(d['results'])==c['expected_public'] and not d.get('conflicts')
    rows.append({**c,'request':request,'response':response,'explanation':explain(q,doc),'demand':asdict(rq) if rq else None,'document_owners':list(zip([p.text for p in rd.parts],rd.owners)),'full_names':{k:sorted(v) for k,v in rd.full_names.items()},'public_presence_passed':passed})
    print(c['id'],passed,d['answer_status'])
svc.repo.close();assert all(sha(ROOT/r['path'])==r['sha256'] for r in held)
save('actual.json',rows)
save('summary.json',{'normal_api_calls':22,'additional_cases':0,'public_presence_passed':sum(r['public_presence_passed'] for r in rows),'failed':[r['id'] for r in rows if not r['public_presence_passed']],'held_unchanged_after':True})
