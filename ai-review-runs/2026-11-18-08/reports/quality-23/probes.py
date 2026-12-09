"""Replay the 109 prior quality controls and isolate amount corrections, denial, and distractors on frozen 23."""
from collections import defaultdict
from contextlib import closing
from copy import deepcopy
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
DEV=ROOT/'reports/development-23'
SNAP=DEV/'code-snapshot'
sys.path[:0]=[str(SNAP/'service'),str(SNAP)]
from doc_service.dispatcher import Service
from doc_service.search import rebuild
from closure_seal import validate_approvals


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def inputs():
    groups=defaultdict(list)
    for r in read(ROOT/'reports/quality-21/probes.json')['service']:
        groups['previous-'+r['group']].append((r['label'],r['query'],r['source'],r['expected']))
    for heading in ('총','모두','도합'):
        q=f'산들 책 배부에 쓴 손수레 {heading} 두 대의 구입 총액은 얼마인가요?'
        for name,text,want in [
            ('same','손수레 '+heading+' 2대의 구입 총액은 8,200원이다.',True),
            ('same-correction','손수레 '+heading+' 2대의 구입 총액은 8,200원이 아니라 7,100원이다.',True),
            ('wrong','손수레 '+heading+' 3대의 구입 총액은 8,200원이다.',False),
            ('other-counter','손수레 두 묶음의 구입 총액은 8,200원이다.',False),
            ('missing','손수레의 구입 총액은 8,200원이다.',False),
            ('foreign-count','손수레 총 3대의 구입 총액은 8,200원이다. 탁자 두 대를 추가했다.',False),
            ('separate-order','손수레 두 대를 주문했다. 손수레 세 대의 구입 총액은 8,200원이다.',False),
            ('rental-count','손수레 두 대의 대여 총액은 8,200원이다. 손수레 세 대의 구입 총액은 8,200원이다.',False),
            ('denial','손수레 두 대의 구입 총액은 8,200원이 아니다.',False),
            ('conditional','손수레 두 대의 구입 총액이 8,200원이라면 주문한다.',False)]:
            groups['combined-'+heading].append((name,q,'산들 책 배부용 '+text,want))
    return groups


def api():
    rows=[]
    for group,cases in inputs().items():
        with closing(Service(ROOT/'bundle/assets', HERE/('state-'+group),search_mode='improved')) as svc:
            for n,(label,q,b,w) in enumerate(cases,1):
                doc=dict(doc_id='local',owner_id='P01',version=n,state='ready',created_at=svc.repo.now(),text=b,
                         metadata=dict(title='자료',category='업무',tags=[]),original_sha256='0'*64,size_bytes=1)
                svc.repo.put('documents','P01','local',doc)
                rebuild(svc,doc)
                req=dict(request_id='quality23-'+label,op='search',token='synthetic-P01-token',args=dict(query=q,limit=1))
                res=json.loads(json.dumps(svc.dispatch(req),ensure_ascii=False))
                assert res['ok'],res
                results=res['data']['results']
                assert all(r['version']==r['indexed_version']==n for r in results)
                ev=[e for r in results for e in r['evidence']]
                assert all(b[e['start']:e['end']]==e['quote'] for e in ev)
                ok=bool(ev)==w if w is not None else all(e.get('state')=='uncertain' for e in ev)
                rows.append(dict(group=group,label=label,query=q,source=b,expected=w,matched=ok,response=res))
    return rows


def approvals():
    spec=read(ROOT/'reports/specification-23/review.json')
    assert spec['passed'] is True and spec['candidate']==DEV.name
    audit=read(ROOT/'reports/development-audit-23.json')
    manifest=read(DEV/'run-input-manifest.json')
    valid=deepcopy(spec);valid['reviewer']='simulated_quality_shape'
    stale=deepcopy(valid);stale['approval_bindings']['paired-results.jsonl']='0'*64
    decisions=[]
    for label,r,w in [('non-review',audit,False),('same-person',spec,False),('stale-data',stale,False),('valid-shape',valid,True)]:
        try:validate_approvals(DEV,manifest,spec,r,audit)
        except AssertionError: got=False
        else: got=True
        decisions.append(dict(label=label,accepted=got,matched=w==got))
    return decisions


if __name__=='__main__':
    checks=approvals()
    rows=api()
    with (HERE/'probes.json').open('x',encoding='utf8') as f:json.dump(dict(service=rows,seal_controls=checks),f,indent=2,ensure_ascii=False)
    print(len(rows),[(r['group'],r['label']) for r in rows if not r['matched']],sum(r['matched'] for r in checks))
