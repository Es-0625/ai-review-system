"""Small same-domain date/role controls on immutable candidate 10, one visible document per request."""
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEV = ROOT / 'reports/development-10'
SNAP = DEV / 'code-snapshot'
sys.path.insert(0,str(SNAP/'service'))
from doc_service.dispatcher import Service
from doc_service.search import rebuild

work = '4월 3일 해솔 표지 교체를 마친 기록을 찾아주세요.'
signed = '해솔 표지 교체가 끝났다고 4월 3일 팀장이 서명한 기록을 찾아주세요.'
write = '해솔 표지 교체를 마쳤다고 4월 5일 작성한 기록을 찾아주세요.'
browse = '4월 5일 해솔 표지 교체 일보'
dual = '해솔 표지 교체에서 서명한 날짜와 보고가 도착한 날짜를 각각 알려주세요.'
single = '해솔 표지 교체 보고의 서명 날짜를 알려주세요.'
decision = '해솔 표지 교체 승인일은 언제인가요?'
two_governors = '해솔 표지 교체를 4월 1일 마쳤고 팀장은 4월 3일 그 완료 보고에 서명했다.'
two_years = '해솔 표지 교체를 마쳤다. 팀장은 2025년 4월 3일 도착한 보고를 살펴본 뒤 2026년 4월 3일 그 완료 보고에 서명했다.'
intro = '해솔 표지 교체를 마쳤다. '
attested = '팀장은 4월 3일 그 완료 보고에 서명했다. '
arrived = '4월 5일 그 완료 보고가 도착했다.'

cases = [
    ('work-donated-by-signature',work,two_governors,False,{}),
    ('work-real-governor',work.replace('3일','1일'),two_governors,True,{'event_date':[4,1]}),
    ('unsigned-work-day-from-signed-form',work,'4월 3일에 서명한 확인서에는 해솔 표지 교체를 마쳤다고 적혀 있다.',False,{}),
    ('direct-performed-control',work,'4월 3일 해솔 표지 교체를 마쳤다.',True,{'event_date':[4,3]}),
    ('decision-donated-by-signature',decision,'해솔 표지 교체를 4월 1일 승인했고 팀장은 4월 3일 그 결정에 서명했다.',True,{'event_date':[4,1]}),
    ('decision-alone',decision,'해솔 표지 교체를 4월 1일 승인했다.',True,{'event_date':[4,1]}),
    ('false-record-date',write,'4월 5일 창고 문을 닫았다. 해솔 표지 교체를 마쳤다.',False,{}),
    ('actual-created-record',write,intro+'이 완료 보고를 4월 5일 작성했다.',True,{}),
    ('false-browse-date',browse,'4월 5일 창고 문을 닫았다. 해솔 표지 교체 일보이다.',False,{}),
    ('explicit-browse-date',browse,'4월 5일 해솔 표지 교체 일보이다.',True,{}),
    ('false-signature-year',signed.replace('4월 3일','2025년 4월 3일'),two_years,False,{}),
    ('correct-signature-year',signed.replace('4월 3일','2026년 4월 3일'),two_years,True,{'signature_date':[4,3]}),
    ('different-report-signature',signed,intro+'팀장은 창고 폐쇄 보고를 읽었다. 팀장은 4월 3일 그 보고에 서명했다.',False,{}),
    ('same-report-signature',signed,intro+attested,True,{'signature_date':[4,3]}),
    ('typed-negated-receipt',dual,intro+attested+'4월 5일 그 완료 보고가 도착하지 않았다.',False,{}),
    ('typed-signature-question',dual,intro+'4월 3일에 팀장이 그 완료 보고에 서명했나요? '+arrived,False,{}),
    ('typed-other-signed-object',dual,intro+'팀장은 4월 3일 출석부에 서명했다. '+arrived,False,{}),
    ('typed-other-received-object',dual,intro+attested+'4월 5일 새 책상이 도착했다.',False,{}),
    ('typed-genuine-pair',dual,intro+attested+arrived,True,{}),
    ('single-signature-from-creation',single,'해솔 표지 교체 보고는 4월 1일에 작성했고 서명하지 않았다.',False,{}),
    ('single-signature-positive',single,'해솔 표지 교체 보고에는 팀장이 4월 3일 서명했다.',True,{}),
]


def main():
    rows=[]
    with closing(Service(ROOT/'bundle/assets', HERE/'probe-state', search_mode='improved')) as svc:
        for n,(label,query,body,support,fields) in enumerate(cases,1):
            doc=dict(doc_id='local',owner_id='P01',version=n,state='ready',created_at=svc.repo.now(),
                     text=body,metadata=dict(title='기록',category='업무',tags=[]),original_sha256='0'*64,size_bytes=1)
            svc.repo.put('documents','P01','local',doc)
            rebuild(svc,doc)
            req=dict(request_id='quality10-dates-'+label,op='search',token='synthetic-P01-token',args=dict(query=query,limit=1))
            resp=json.loads(json.dumps(svc.dispatch(req),ensure_ascii=False))
            assert resp['ok']
            data=resp['data']
            assert all(x['version']==x['indexed_version']==n for x in data['results'])
            ev=[e for x in data['results'] for e in x['evidence']]
            matched=bool(ev)==support and (not fields or bool(ev) and all(ev[0].get(k)==v for k,v in fields.items()))
            rows.append(dict(label=label,query=query,source=body,expect_support=support,expected_fields=fields,
                             answer_status=data['answer_status'],matched=matched,evidence=ev))
    with (HERE/'probes.json').open('x',encoding='utf8') as f:json.dump(rows,f,indent=2,ensure_ascii=False)
    print('controls',len(rows),'match',sum(r['matched'] for r in rows),'misses',[r['label'] for r in rows if not r['matched']])


if __name__=='__main__':
    main()
