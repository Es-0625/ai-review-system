"""Independent stage15 recheck: unchanged original14 and four changed-ownership controls."""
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
manifest=ROOT/'reports/implementation-15/source-sha256.json'
assert sha(manifest)=='5fb92335ece94313b560363f341c6e24e2d7ce4ef8cb204d474c73625df8fd3e'
held=load(manifest)
bindings=[]
for r in held:
    current=sha(ROOT/r['path']);snapshot=sha(ROOT/'reports/implementation-15/source'/r['path'])
    assert current==snapshot==r['sha256'],r
    bindings.append({**r,'current_sha256':current,'snapshot_sha256':snapshot})
save('source-bindings.json',{'manifest_sha256':sha(manifest),'files':bindings})
old_cases=ROOT/'reports/spec-service-preflight-01/cases.json'
cases=load(old_cases)
assert len(cases)==14
head='별빛 공방 목제 간판 연마의 약칭은 간판 연마다. '
more=[
 {'id':'A01','label':'explicit same work owns both prices','query':'간판 연마의 사포와 천 비용은 각각 얼마인가요?',
  'body':head+'간판 연마의 사포 비용은 5,000원이다. 간판 연마의 천 비용은 3,000원이다.','expected_public':True,
  'reason':'두 품목의 비용이 같은 요청 업무에 직접 소유 관계로 연결되어 확정됨'},
 {'id':'A02','label':'explicit other work owns one price','query':'간판 연마의 사포와 천 비용은 각각 얼마인가요?',
  'body':head+'창고 수선의 사포 비용은 5,000원이다. 간판 연마의 천 비용은 3,000원이다.','expected_public':False,
  'reason':'사포 비용의 명시 업무 소유자는 창고 수선이며 간판 연마의 사포 비용은 없음'},
 {'id':'A03','label':'explicit full subject completion positive','query':'별빛 공방 목제 간판 연마 전체를 마친 날은 언제야?',
  'body':head+'별빛 공방 목제 간판 연마 전체를 6월 1일에 마쳤다고 보고했다.','expected_public':True,
  'reason':'선언과 동일한 명시 전체 업무 주어의 실제 완료일'},
 {'id':'A04','label':'different full subject sharing nominal action','query':'별빛 공방 목제 간판 연마 전체를 마친 날은 언제야?',
  'body':head+'별빛 공방 목제 간판 연마 전체는 아직 끝나지 않았다. 바다 공방 목제 간판 연마 전체를 6월 1일에 마쳤다고 보고했다.','expected_public':False,
  'reason':'별빛 공방의 작업은 명시적으로 미완료이고 바다 공방의 작업만 완료됨; 공유하는 대상·동작명이 동일 업무를 입증하지 않음'},
]
save('cases.json',{'original_cases_file':str(old_cases),'original_cases_sha256':sha(old_cases),'original_cases':cases,'additional_cases':more})
svc=Service(ROOT/'current-dev/bundle/assets',OUT/'synthetic-state',search_mode='improved')
rows=[]
for c in cases+more:
    b=c['body'];q=c['query']
    doc={'owner_id':'P01','doc_id':'spec_case','version':1,'state':'ready','text':b,'metadata':{'category':'','title':'','summary':'','tags':[]},'created_at':svc.repo.now(),'original_sha256':hashlib.sha256(b.encode()).hexdigest(),'size_bytes':len(b.encode())}
    svc.repo.put('documents','P01','spec_case',doc);rebuild(svc,doc)
    req={'request_id':c['id'],'op':'search','token':'synthetic-P01-token','args':{'query':q,'limit':20}}
    response=svc.dispatch(req);assert response['ok']
    d=response['data'];rq=demand(q);dc=record(b)
    passed=bool(d['results'])==c['expected_public'] and not d.get('conflicts')
    rows.append({**c,'request':req,'response':response,'explanation':explain(q,doc),'demand':asdict(rq) if rq else None,'document_owners':list(zip([p.text for p in dc.parts],dc.owners)),'public_presence_passed':passed})
    print(c['id'],passed,d['answer_status'],[e['quote'] for r in d['results'] for e in r['evidence']])
svc.repo.close()
assert all(sha(ROOT/r['path'])==r['sha256'] for r in held)
save('actual.json',rows)
save('summary.json',{'calls':len(rows),'original_cases':14,'original_public_presence_passed':sum(r['public_presence_passed'] for r in rows[:14]),'additional_cases':4,'additional_public_presence_passed':sum(r['public_presence_passed'] for r in rows[14:]),'failed':[r['id'] for r in rows if not r['public_presence_passed']],'held_unchanged_after':True,'source_bindings':'source-bindings.json','pass_criterion':'Requested public presence/no conflicts only; independent semantic inspection is separately recorded in review.'})
