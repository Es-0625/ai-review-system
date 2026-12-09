"""Repeat the six frozen quality controls on held stage25; no new cases."""
from pathlib import Path
from dataclasses import asdict
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'service'))
from closure_artifacts import code_files,inventory,sha
from doc_service.dispatcher import Service
from doc_service.search import rebuild,explain
from doc_service.declared_work import record
from doc_service.document_events import occurrences,observation_key
from doc_service.document_request import demand
def load(p):return json.loads(p.read_text('utf8'))
def save(n,x):
    with (OUT/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
manifest=ROOT/'reports/implementation-25/source-sha256.json'
assert sha(manifest)=='620f3c6825cebbb3c0917cd6844d76ea1eb10db5782db52bb3652e9c13dd49b0'
held=load(manifest);bindings=[]
before=inventory(code_files());assert len(before)==160
save('source-before.json',before)
for row in held:
    current=sha(ROOT/row['path']);snapshot=sha(ROOT/'reports/implementation-25/source'/row['path'])
    assert current==snapshot==row['sha256']
    bindings.append({**row,'current_sha256':current,'snapshot_sha256':snapshot})
quality=ROOT/'reports/quality-final-01'
quality_hold=load(quality/'held-files.json');assert len(quality_hold['files'])==13
assert all(sha(Path(r['path']))==r['sha256'] for r in quality_hold['files'])
quality_before={r['path']:r['sha256'] for r in load(quality/'source-before.json')}
changed=[r['path'] for r in before if quality_before[r['path']]!=r['sha256']]
assert set(changed)=={'service/doc_service/document_events.py','service/doc_service/named_search.py','tests/test_successor_named_search.py'}
harness=load(ROOT/'reports/harness-hold-02.json')
assert all(sha(ROOT/r['path'])==r['sha256'] for r in harness['source_manifest'])
save('source-bindings.json',{'source_manifest_sha256':sha(manifest),'files':bindings,'changed_since_quality_stage23':changed,
    'quality_13_held_files_unchanged':True,'quality_hold_sha256':sha(quality/'held-files.json'),'harness_11_unchanged':True})
with (OUT/'cases.json').open('xb') as f:f.write((quality/'cases.json').read_bytes())
cases=load(OUT/'cases.json');assert len(cases)==6
save('original-failure-reference.json',{'cases_sha256':sha(quality/'cases.json'),
    'actual_sha256':sha(quality/'actual.json'),'quality_review_sha256':sha(quality/'review.json'),
    'original_passed':4,'original_failed':['QF-C03','QF-C04'],
    'original_quality_passed':load(quality/'review.json')['passed'],'unchanged_expectations':True})
svc=Service(ROOT/'current-dev/bundle/assets',OUT/'synthetic-state',search_mode='improved');actual=[]
for case in cases:
    body=case['body'];query=case['query']
    doc={'owner_id':'P01','doc_id':'quality_case','version':1,'state':'ready','text':body,
        'metadata':{'category':'','title':'','summary':'','tags':[]},'created_at':svc.repo.now(),
        'original_sha256':hashlib.sha256(body.encode()).hexdigest(),'size_bytes':len(body.encode())}
    svc.repo.put('documents','P01','quality_case',doc);rebuild(svc,doc)
    request={'request_id':case['id'],'op':'search','token':'synthetic-P01-token','args':{'query':query,'limit':20}}
    response=svc.dispatch(request);assert response['ok']
    parsed=record(body);events=[(e,observation_key(parsed,e)) for owner in parsed.names for e in occurrences(parsed,owner)]
    data=response['data'];passed=bool(data['results'])==case['expected_public']
    if not case['expected_public']:
        passed=passed and data['answer_status']=='ambiguous' and len(data.get('conflicts',[]))==1
        passed=passed and len(data['conflicts'][0]['evidence'])==2 and {e['state'] for e in data['conflicts'][0]['evidence']}=={'done','not_done'}
    else:passed=passed and data['answer_status']=='supported' and not data.get('conflicts')
    actual.append({**case,'request':request,'response':response,'explanation':explain(query,doc),
        'parsed_demand':asdict(demand(query)) if demand(query) else None,
        'parsed_events':[{'event':asdict(e),'observation_key':key} for e,key in events],'passed':passed})
    print(case['id'],passed,'results',len(data['results']),'conflict_docs',len(data.get('conflicts',[])),data['answer_status'])
svc.repo.close()
save('actual.json',actual)
assert inventory(code_files())==before
assert all(sha(Path(r['path']))==r['sha256'] for r in quality_hold['files'])
save('summary.json',{'normal_api_search_calls':6,'diagnostic_explain_calls':6,'new_cases':0,
    'passed':sum(r['passed'] for r in actual),'failed':[r['id'] for r in actual if not r['passed']],
    'source_160_unchanged_after':True,'quality_13_held_files_unchanged_after':True,
    'full_tests_rerun':False,'formal_development_or_audit_calls':0,'fresh_semantics_opened':False})
