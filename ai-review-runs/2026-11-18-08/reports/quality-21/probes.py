"""Public API replay and controlled amount/quantity contrasts on frozen 21."""
from collections import defaultdict
from contextlib import closing
from copy import deepcopy
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
DEV=ROOT/'reports/development-21'
SNAP=DEV/'code-snapshot'
sys.path[:0]=[str(SNAP/'service'),str(SNAP)]
from doc_service.dispatcher import Service
from doc_service.search import rebuild
from closure_seal import validate_approvals


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def inputs():
    groups=defaultdict(list)
    for row in read(ROOT/'reports/quality-19/probes.json')['service']:
        groups['previous-'+row['group']].append((row['label'],row['query'],row['source'],row['expected']))
    qs='산들 책 배부에 쓴 손수레 두 대의 구입 총액은 얼마인가요?'
    prefix='산들 책 배부용 손수레'
    for form,query in [('native',qs),('digits',qs.replace('두 대','2대'))]:
        for label,source,want in [
            ('same',prefix+' 두 대의 구입 총액은 8,200원이다.',True),
            ('wrong',prefix+' 세 대의 구입 총액은 8,200원이다.',False),
            ('missing',prefix+'의 구입 총액은 8,200원이다.',False),
            ('other-role',prefix+' 두 대의 대여 총액은 8,200원이다.',False),
            ('other-item',prefix+' 세 대의 구입 총액은 8,200원이다. 탁자 두 대도 받았다.',False),
            ('wrong-basis',prefix+' 두 대의 구입 단가는 8,200원이다.',False)]:
            groups['counts-'+form].append((label,query,source,want))
    groups['unconstrained']=[('unspecified','산들 책 배부에 쓴 손수레의 구입 총액은 얼마인가요?',prefix+' 세 대의 구입 총액은 8,200원이다.',True)]
    ax=read(ROOT/'reports/specification-21/ax048-transaction-context.json')[0]['query']
    for label,count,want in [('same','열여섯 장',True),('unit-mismatch','열여섯 묶음',False)]:
        groups['counter'].append((label,ax,'들누리 우편벽 봉투 분류용 골판 표지 '+count+'의 구입 총액은 14,400원이다.',want))
    for i,requested in enumerate(['구입 비용','대여료','판매 가격','인쇄비']):
        for j,stated in enumerate(['구입 비용','대여료','판매 가격','인쇄비']):
            groups['transaction-matrix'].append((f'{i}-{j}','산들 책 배부에 쓴 손수레의 '+requested+'는 얼마인가요?',
                prefix+'의 '+stated+'는 8,200원이다.',requested==stated))
    return groups


def public():
    all_rows=[]
    for group,cases in inputs().items():
        with closing(Service(ROOT/'bundle/assets',HERE/('state-'+group),search_mode='improved')) as svc:
            for n,(label,q,b,want) in enumerate(cases,1):
                doc=dict(doc_id='local',owner_id='P01',version=n,state='ready',created_at=svc.repo.now(),text=b,
                         metadata=dict(title='자료',category='업무',tags=[]),original_sha256='0'*64,size_bytes=1)
                svc.repo.put('documents','P01','local',doc)
                rebuild(svc,doc)
                req=dict(request_id='quality21-'+label,op='search',token='synthetic-P01-token',args=dict(query=q,limit=1))
                r=json.loads(json.dumps(svc.dispatch(req),ensure_ascii=False))
                assert r['ok']
                evidence=[e for x in r['data']['results'] for e in x['evidence']]
                assert all(x['version']==x['indexed_version']==n for x in r['data']['results'])
                assert all(b[e['start']:e['end']]==e['quote'] for e in evidence)
                matched=bool(evidence)==want if want is not None else all(e.get('state')=='uncertain' for e in evidence)
                all_rows.append(dict(group=group,label=label,query=q,source=b,expected=want,matched=matched,response=r))
    return all_rows


def seals():
    manifest=read(DEV/'run-input-manifest.json'); spec=read(ROOT/'reports/specification-21/review.json'); audit=read(ROOT/'reports/development-audit-21.json')
    alternate=deepcopy(spec);alternate['reviewer']='simulated_validation_role'
    stale=deepcopy(alternate);stale['approval_bindings']['paired-results.jsonl']='0'*64
    results=[]
    for key,r,expected in [('stale',stale,False),('audit',audit,False),('same',spec,False),('wellformed',alternate,True)]:
        try:validate_approvals(DEV,manifest,spec,r,audit)
        except AssertionError: got=False
        else: got=True
        results.append(dict(label=key,accepted=got,matched=got==expected))
    return results


if __name__=='__main__':
    rows=public()
    saved=dict(service=rows,seal_controls=seals())
    with (HERE/'probes.json').open('x',encoding='utf8') as f:json.dump(saved,f,ensure_ascii=False,indent=2)
    print(len(rows),[(r['group'],r['label']) for r in rows if not r['matched']])
