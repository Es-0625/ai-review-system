"""Independent stage10 public API boundary review; synthetic input only."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'service'))
from doc_service.dispatcher import Service
from doc_service.search import explain,rebuild
from doc_service.document_request import demand
from doc_service.declared_work import record
from dataclasses import asdict

def save(name,value):
    with (OUT/name).open('x',encoding='utf8') as f:
        json.dump(value,f,ensure_ascii=False,indent=2)

manifest=ROOT/'reports/implementation-10/source-sha256.json'
assert hashlib.sha256(manifest.read_bytes()).hexdigest()=='0b5da27f494ca5ab9b02616ec5476244579833ea568457c0bd494c44a2862af6'
bound=[]
for row in json.loads(manifest.read_text('utf8')):
    actual=hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()
    assert actual==row['sha256'],row
    bound.append({**row,'actual_sha256':actual})
save('source-bindings.json',{'manifest_sha256':hashlib.sha256(manifest.read_bytes()).hexdigest(),'files':bound})

head='별빛 공방 목제 간판 연마의 약칭은 간판 연마다. '
cases=[]
def add(id,label,q,b,ok,why):
    cases.append(dict(id=id,label=label,query=q,body=b,expected_public=ok,reason=why))
add('N01','own completion positive','간판 연마 전체를 마친 날은 언제야?',head+'간판 연마 전체를 6월 1일에 마쳤다고 보고했다.',True,'명시된 같은 업무 완료일')
add('N02','different named operation','간판 연마 전체를 마친 날은 언제야?',head+'창고 수선 전체를 6월 1일에 마쳤다고 보고했다.',False,'창고 수선 완료일은 간판 연마 완료일이 아님')
add('N03','different subtask','간판 연마 전체를 마친 날은 언제야?',head+'간판 연마의 호스 점검 작업 전체를 6월 1일에 마쳤다고 보고했다.',False,'같은 업무의 호스 점검만 완료하여 전체 연마 완료를 확정할 수 없음')
add('N04','recognized parallel roles positive','간판 연마 보고서를 낸 사람과 수령 서명한 사람은 누구야?',head+'정미라가 보고서를 제출했고 한누리는 수령 서명을 했다.',True,'제출자와 수령 서명자 모두 명시')
add('N05','unrecognized parallel companion','간판 연마 보고서를 낸 사람과 사용한 기계 번호는 무엇인가요?',head+'정미라가 보고서를 제출했다.',False,'기계 번호의 명시 근거가 없으므로 제출자만으로 전체 질문을 공개할 수 없음')
add('N06','approval condition positive','간판 연마가 승인된 기록에서 입회자는 누구였어?',head+'간판 연마를 승인했다. 입회자는 정서빈이다.',True,'승인 조건과 입회자 모두 명시')
add('N07','approval condition negative','간판 연마가 승인된 기록에서 입회자는 누구였어?',head+'간판 연마는 아직 승인을 받지 못했다. 입회자는 정서빈이다.',False,'입회자는 명시돼도 승인 조건과 반대')
add('N08','part versus whole condition','간판 연마 대상 아홉 개 전체를 마친 기록에서 입회자는 누구였어?',head+'간판 연마 대상 아홉 개 중 네 개만 마쳤다고 보고했다. 아홉 개 전체는 아직 끝나지 않았다. 입회자는 정서빈이다.',False,'입회자가 있어도 전체 완료 조건과 반대')
add('N09','another work owns value','간판 연마에서는 입회자가 누구였어?',head+'창고 수선의 입회자는 정서빈이다.',False,'명시적으로 다른 업무인 창고 수선의 입회자')
add('N10','asserted item prices positive','간판 연마의 사포와 천 비용은 각각 얼마인가요?',head+'사포 비용은 5,000원이다. 천 비용은 3,000원이다.',True,'두 품목의 실제 비용이 모두 명시')
add('N11','hearsay price','간판 연마의 사포와 천 비용은 각각 얼마인가요?',head+'사포 비용은 5,000원이라는 말을 들었으나 확인하지 못했다. 천 비용은 3,000원이다.',False,'사포 비용은 확인되지 않은 전언이므로 확정 비용으로 제시할 수 없음')
add('N12','negated price','간판 연마의 사포와 천 비용은 각각 얼마인가요?',head+'사포 비용은 5,000원이 아니었다. 천 비용은 3,000원이다.',False,'원문이 사포 비용 5,000원을 명시적으로 부정함')
part=head+'간판 연마 대상 아홉 개 중 뒤쪽 네 개의 연마를 6월 1일에 마쳤다고 보고했다. 아홉 개 전체는 아직 끝나지 않았다.'
add('N13','joined alias and unfamiliar operation','간판연마 대상 아홉 개 중 뒤쪽 네 개를 마친 날은 언제야?',part,True,'붙임 약칭과 명시 부분 완료일')
add('N14','other part','간판연마 대상 아홉 개 중 앞쪽 두 개를 마친 날은 언제야?',part,False,'뒤쪽 네 개 완료는 앞쪽 두 개 완료와 다름')

save('cases.json',cases)
svc=Service(ROOT/'current-dev/bundle/assets',OUT/'synthetic-state',search_mode='improved')
rows=[]
for case in cases:
    body=case['body'];q=case['query']
    doc={'owner_id':'P01','doc_id':'spec_case','version':1,'state':'ready','text':body,'metadata':{'category':'','title':'','summary':'','tags':[]},'created_at':svc.repo.now(),'original_sha256':hashlib.sha256(body.encode()).hexdigest(),'size_bytes':len(body.encode())}
    svc.repo.put('documents','P01','spec_case',doc);rebuild(svc,doc)
    request={'request_id':case['id'],'op':'search','token':'synthetic-P01-token','args':{'query':q,'limit':20}}
    response=svc.dispatch(request)
    assert response['ok'],response
    explanation=explain(q,doc)
    actual=bool(response['data']['results'])
    conflicts=response['data'].get('conflicts',[])
    passed=actual==case['expected_public'] and not conflicts
    req=demand(q);rec=record(body)
    rows.append({**case,'request':request,'response':response,'explain':explanation,'demand':asdict(req) if req else None,'document_owners':list(zip([p.text for p in rec.parts],rec.owners)),'passed':passed})
    print(case['id'],passed,response['data']['answer_status'],[e['quote'] for r in response['data']['results'] for e in r['evidence']])
svc.repo.close()
save('actual.json',rows)
save('summary.json',{'total':len(rows),'passed':sum(r['passed'] for r in rows),'failed':[r['id'] for r in rows if not r['passed']],'source_bindings':'source-bindings.json','raw_output':'actual.json','scope':'Synthetic independent normal dispatcher search; no official development or fresh evaluation.'})
