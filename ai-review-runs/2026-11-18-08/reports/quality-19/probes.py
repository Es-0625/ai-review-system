"""Actual normal-service comparisons on the development-19 snapshot."""
from contextlib import closing
from pathlib import Path
from copy import deepcopy
import hashlib
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEV = ROOT / 'reports/development-19'
SNAP = DEV / 'code-snapshot'
sys.path[:0] = [str(SNAP/'service'), str(SNAP)]
from doc_service.dispatcher import Service
from doc_service.search import rebuild
import closure_seal


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def cases():
    prior=read(ROOT/'reports/quality-12/probes.json')['public']+read(ROOT/'reports/quality-12/clock-occurrences.json')
    for x in prior:
        yield x['group'],x['label'],x['query'],x['source'],x['expected']
    color='해솔 안내소 출입증은 어떤 색인가요?'
    measure='해솔 안내소 출입증의 무게는 몇 킬로그램인가요?'
    price='산들 책 배부에 쓴 손수레의 대여료는 얼마인가요?'
    location='해솔 전시관 음향기 시운전 뒤 장치별 설명서는 어디에 모아 두었나요?'
    for group,query,prefix,examples in [
        ('color',color,'해솔 안내소 장부. ',[
            ('direct','출입증은 초록색이다.',True),('denied','출입증은 초록색이 아니다.',False),
            ('conditional','출입증이 초록색이면 가져온다.',False),
            ('spatial-adjunct','출입증 옆의 스티커는 초록색이다.',False),
            ('corrective','출입증은 초록색이 아니라 파란색이다.',True),
            ('question','출입증은 초록색인가요?',False)]),
        ('measure',measure,'해솔 안내소 장부. ',[
            ('direct','출입증의 무게는 2킬로그램이다.',True),
            ('denied','출입증의 무게는 2킬로그램이 아니다.',False),
            ('spatial-adjunct','출입증 옆의 상자는 2킬로그램이다.',False)]),
        ('price',price,'산들 책 배부용 ',[
            ('direct','손수레의 대여료는 8,200원이다.',True),
            ('denied','손수레의 대여료는 8,200원이 아니다.',False),
            ('conditional','손수레의 대여료가 8,200원이라면 대여하겠다.',False),
            ('spatial-adjunct','손수레 옆에 둔 수레의 대여료는 8,200원이다.',False),
            ('corrective','손수레의 대여료는 8,200원이 아니라 6,100원이다.',True)]),
        ('manual',location,'해솔 전시관 음향기 두 대를 설치했다. ',[
            ('direct','음향기 설명서를 빨간 서랍 안에 모아 두었다.',True),
            ('spatial-adjunct','음향기 설명서 옆의 전단을 빨간 서랍 안에 모아 두었다.',False),
            ('foreign-owner','복사기 설명서를 빨간 서랍 안에 모아 두었다.',False),
            ('coordination','복사기, 음향기를 함께 시운전했다. 그 장치의 설명서를 빨간 서랍 안에 모아 두었다.',False),
            ('single-referent','음향기를 시운전했다. 그 장치의 설명서를 빨간 서랍 안에 모아 두었다.',True)])]:
        for label,b,want in examples:
            yield group,label,query,prefix+b,want


def execute():
    given=list(cases())
    results=[]
    for group in dict.fromkeys(c[0] for c in given):
        with closing(Service(ROOT/'bundle/assets',HERE/('state-'+group),search_mode='improved')) as svc:
            for n,(g,label,q,b,want) in enumerate((c for c in given if c[0]==group),1):
                doc=dict(doc_id='local',owner_id='P01',version=n,state='ready',created_at=svc.repo.now(),text=b,
                         metadata=dict(title='자료',category='업무',tags=[]),original_sha256='0'*64,size_bytes=1)
                svc.repo.put('documents','P01','local',doc)
                rebuild(svc,doc)
                req=dict(request_id='quality19-'+label,op='search',token='synthetic-P01-token',args=dict(query=q,limit=1))
                resp=json.loads(json.dumps(svc.dispatch(req),ensure_ascii=False))
                assert resp['ok'],resp
                data=resp['data']
                assert all(r['version']==r['indexed_version']==n for r in data['results'])
                evidence=[e for x in data['results'] for e in x['evidence']]
                for e in evidence:
                    assert b[e['start']:e['end']]==e['quote']
                ok=bool(evidence)==want if want is not None else all(e.get('state')=='uncertain' for e in evidence)
                results.append(dict(group=g,label=label,query=q,source=b,expected=want,matched=ok,response=resp))
    return results


def seal_controls():
    manifest=read(DEV/'run-input-manifest.json')
    spec=read(ROOT/'reports/specification-19/review.json')
    audit=read(ROOT/'reports/development-audit-19.json')
    good=deepcopy(spec)
    good['reviewer']='simulated_shape_positive_only'
    stale=deepcopy(good)
    stale['approval_bindings']['paired-results.jsonl']='0'*64
    cases=[]
    for name,obj,expect in [('nonreview',audit,False),('same_reviewer',spec,False),('stale',stale,False),('valid_shape',good,True)]:
        try:closure_seal.validate_approvals(DEV,manifest,spec,obj,audit)
        except AssertionError: got=False
        else: got=True
        cases.append(dict(label=name,matched=got==expect,accepted=got))
    return cases

if __name__=='__main__':
    rows=execute()
    result={'service':rows,'seal_controls':seal_controls()}
    with (HERE/'probes.json').open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
    print({g:(sum(r['matched'] for r in rows if r['group']==g),sum(r['group']==g for r in rows)) for g in dict.fromkeys(r['group'] for r in rows)})
    print([(r['group'],r['label']) for r in rows if not r['matched']])
