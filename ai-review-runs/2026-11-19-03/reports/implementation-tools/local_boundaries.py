"""Replay unregistered action/role controls through authorized public dispatch."""
import hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'service'))
from doc_service.dispatcher import Service
from doc_service.search import rebuild
stage=Path(sys.argv[1]); rows=[]
svc=Service(Path('current-dev/bundle/assets').resolve(),stage/'local-boundary-state',search_mode='improved')
def run(label,q,b,expected,conflicts=None,value=None):
    doc={'owner_id':'P01','doc_id':'item','version':1,'state':'ready','text':b,
         'metadata':{'category':'','title':'','summary':'','tags':[]},'created_at':svc.repo.now(),
         'original_sha256':hashlib.sha256(b.encode()).hexdigest(),'size_bytes':len(b.encode())}
    svc.repo.put('documents','P01','item',doc)
    rebuild(svc,doc)
    req={'request_id':str(len(rows)),'op':'search','token':'synthetic-P01-token','args':{'query':q,'limit':20}}
    response=svc.dispatch(req); data=response['data']
    items=[e for r in data['results'] for e in r['evidence']]
    alt=[e for r in data.get('conflicts',[]) for e in r['evidence']]
    def offsets(o):
        if isinstance(o,list):return all(offsets(i) for i in o)
        if isinstance(o,dict):
            if 'quote' in o and b[o['start']:o['end']]!=o['quote']:return False
            return all(offsets(v) for v in o.values())
        return True
    correct=data['answer_status']==expected and offsets(items+alt) and bool(items)==(expected=='supported')
    if value:correct=correct and any(value in e['quote'] for e in items)
    if conflicts:correct=correct and {e['state'] for e in alt}==conflicts
    rows.append(dict(label=label,query=q,body=b,request=req,response=response,expected=expected,passed=correct))

q='깃대 열한 대 전체의 방청을 마쳤다는 기록을 찾아 주세요.'
yes='5월 8일 오전 10시 현재 깃대 열한 대 전체의 방청을 마쳤다.'
no='5월 8일 오전 10시 현재 깃대 열한 대 전체의 방청은 마무리하지 못했다.'
for a,b in ((yes,no),(no,yes)):run('opposite-order-'+str(len(rows)),q,a+' '+b,'ambiguous',{'done','not_done'})
for label,changed in [('earlier',no.replace('5월 8일','5월 7일')),('earlier-hour',no.replace('오전 10시','오전 9시')),('partial',no.replace('열한 대 전체','열한 대 중 첫 두 대')),('different-material',no.replace('깃대','기둥'))]:
    run(label,q,yes+' '+changed,'supported',value='마쳤다')
run('unlisted-object-mismatch',q,yes.replace('깃대','기둥'),'insufficient_evidence')
run('unlisted-operation-mismatch',q,yes.replace('방청','보수'),'insufficient_evidence')
q='풍향 깃대 방청의 검수처는 어디인가요?'
run('new-field',q,'풍향 깃대 방청의 검수처는 서쪽 시험실이다.','supported',value='서쪽 시험실')
run('other-owner',q,'풍향 깃대 방청을 논의했다. 배수관 도색의 검수처는 서쪽 시험실이다.','insufficient_evidence')
run('value-conditional',q,'풍향 깃대 방청의 검수처는 서쪽 시험실일 수도 있다.','insufficient_evidence')
body='동부 수장고 창호 교체 기록. 창호 교체 중 통행 안내를 맡을 사람은 김하늘이다.'
run('unlinked-extra-request','창호 교체 중 통행 안내를 맡을 사람과 기계 번호를 알려 주세요.',body,'insufficient_evidence')
q='깃대 방청이 승인된 기록에서 통행 안내를 맡을 사람은 누구인가요?'
line='깃대 방청 중 통행 안내를 맡을 사람은 당직 강보리이다.'
run('field-plus-approval',q,'담당자는 깃대 방청을 승인했다. '+line,'supported',value='강보리')
run('field-plus-refusal',q,'담당자는 깃대 방청을 불허했다. '+line,'insufficient_evidence')
q='여나래의 창호 교체 완료보고가 수장고에 접수된 날짜와 시각을 찾아 주세요.'
b='창호 전체 교체를 5월 1일 오전 10시에 마쳤다는 송은솔의 완료보고가 5월 2일 오전 9시에 수장고에 접수되었다.'
run('foreign-reporter',q,b,'insufficient_evidence')
run('foreign-receiver',q.replace('여나래','송은솔').replace('수장고에','안내소에'),b,'insufficient_evidence')
run('linked-report-and-stamp',q.replace('여나래','송은솔'),b,'supported',value='5월 2일 오전 9시')
svc.repo.close()
with (stage/'local-boundary-cases.json').open('x',encoding='utf8') as f:json.dump(rows,f,ensure_ascii=False,indent=1)
print(len(rows),sum(x['passed'] for x in rows),[x['label'] for x in rows if not x['passed']])
