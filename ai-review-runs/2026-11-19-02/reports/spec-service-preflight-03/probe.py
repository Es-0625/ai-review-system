"""Independent stage21 recheck, unchanged18 plus two ownership boundary pairs."""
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
manifest=ROOT/'reports/implementation-21/source-sha256.json'
assert sha(manifest)=='6eec25a8fea380c76b080a037eec34e8acf8213ac332123fcf7033d9d7b1120f'
held=load(manifest);binding=[]
for r in held:
    current=sha(ROOT/r['path']);snapshot=sha(ROOT/'reports/implementation-21/source'/r['path'])
    assert current==snapshot==r['sha256']
    binding.append({**r,'current_sha256':current,'snapshot_sha256':snapshot})
save('source-bindings.json',{'manifest_sha256':sha(manifest),'files':binding})
prior_path=ROOT/'reports/spec-service-preflight-02/cases.json'
prior=load(prior_path);cases=prior['original_cases']+prior['additional_cases'];assert len(cases)==18
head='별빛 공방 목제 간판 연마의 약칭은 간판 연마다. '
body=head+'간판 연마에서 입회자는 정서빈이다.'
more=[
 {'id':'B01','label':'same organization genitive qualifier','query':'별빛 공방의 간판 연마에서 입회자는 누구였어?',
  'body':body,'expected_public':True,'reason':'명시 기관 별빛 공방과 선언된 약칭의 업무가 같고 해당 업무 입회자를 직접 확정함'},
 {'id':'B02','label':'different organization genitive qualifier','query':'바다 공방의 간판 연마에서 입회자는 누구였어?',
  'body':body,'expected_public':False,'reason':'원문에는 별빛 공방 업무 입회자만 있고 질문이 명시한 바다 공방의 같은 동작 업무 입회자는 없음'},
 {'id':'B03','label':'earlier implicit price and later same explicit owner','query':'간판 연마의 사포와 천 비용은 각각 얼마인가요?',
  'body':head+'사포 비용은 5,000원이고 간판 연마의 천 비용은 3,000원이다.','expected_public':True,
  'reason':'앞 품목은 선언 업무를 이어받고 뒤 품목도 같은 업무를 명시하며 두 값 모두 확정됨'},
 {'id':'B04','label':'earlier implicit price and later foreign explicit owner','query':'간판 연마의 사포와 천 비용은 각각 얼마인가요?',
  'body':head+'사포 비용은 5,000원이고 창고 수선의 천 비용은 3,000원이다.','expected_public':False,
  'reason':'뒤 품목의 천 비용은 명시적으로 창고 수선 소유이며 간판 연마의 천 비용을 입증하지 않음'},
]
save('cases.json',{'original_cases_file':str(prior_path),'original_cases_sha256':sha(prior_path),'original_cases':cases,'additional_cases':more})
svc=Service(ROOT/'current-dev/bundle/assets',OUT/'synthetic-state',search_mode='improved')
rows=[]
for c in cases+more:
    b=c['body'];q=c['query'];doc={'owner_id':'P01','doc_id':'spec_case','version':1,'state':'ready','text':b,'metadata':{'category':'','title':'','summary':'','tags':[]},'created_at':svc.repo.now(),'original_sha256':hashlib.sha256(b.encode()).hexdigest(),'size_bytes':len(b.encode())}
    svc.repo.put('documents','P01','spec_case',doc);rebuild(svc,doc)
    request={'request_id':c['id'],'op':'search','token':'synthetic-P01-token','args':{'query':q,'limit':20}}
    response=svc.dispatch(request);assert response['ok']
    d=response['data'];rd=record(b);rq=demand(q)
    passed=bool(d['results'])==c['expected_public'] and not d.get('conflicts')
    rows.append({**c,'request':request,'response':response,'explanation':explain(q,doc),'demand':asdict(rq) if rq else None,'document_owners':list(zip([p.text for p in rd.parts],rd.owners)),'full_names':{k:sorted(v) for k,v in rd.full_names.items()},'public_presence_passed':passed})
    print(c['id'],passed,d['answer_status'],[e['quote'] for r in d['results'] for e in r['evidence']])
svc.repo.close();assert all(sha(ROOT/r['path'])==r['sha256'] for r in held)
save('actual.json',rows)
save('summary.json',{'normal_api_calls':len(rows),'original18_presence_passed':sum(r['public_presence_passed'] for r in rows[:18]),'additional4_presence_passed':sum(r['public_presence_passed'] for r in rows[18:]),'failed':[r['id'] for r in rows if not r['public_presence_passed']],'held_unchanged_after':True,'meaning_review':'Separate manual semantic readback to be bound in review; counts here only cover public presence and no conflicts.'})
