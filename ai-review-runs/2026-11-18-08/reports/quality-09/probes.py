"""Dispatch historical negatives and work-date/signing-date minimal pairs against immutable 09."""
from contextlib import closing
from copy import deepcopy
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
DEV=ROOT/'reports/development-09'
SNAP=DEV/'code-snapshot'
sys.path[:0]=[str(SNAP/'service'),str(SNAP)]
from doc_service.dispatcher import Service
from doc_service.search import rebuild
import closure_seal


def read(p):
    return json.loads(p.read_text(encoding='utf8'))


def run():
    previous=read(HERE.parent/'quality-07/probes.json')['service']
    cases=[(r['label'],r['query'],r['body'],r['expected_supported'],r['acceptable_states'],'unasserted') for r in previous]
    source='4월 1일 해솔 표지 교체를 마쳤다. 팀장은 4월 3일 그 완료 보고에 서명했다.'
    q='해솔 표지 교체가 끝났다고 팀장이 서명한 기록을 찾아주세요.'
    cases+= [
        ('requested_sign_day_wrong',q.replace('팀장이','4월 1일 팀장이'),source,False,[],None),
        ('requested_sign_day_correct',q.replace('팀장이','4월 3일 팀장이'),source,True,['done'],[4,3]),
        ('requested_work_day_correct','4월 1일 '+q,source,True,['done'],[4,3]),
        ('requested_work_day_wrong','4월 3일 '+q,source,False,[],None),
        ('signature_negative',q,source.replace('서명했다','서명하지 않았다'),False,[],None),
        ('signature_other_signer',q,source.replace('팀장은','서기는'),False,[],None),
        ('signature_other_object',q,source.replace('그 완료 보고에','출석부에'),False,[],None),
        ('signature_own_date',q,'해솔 표지 교체를 마쳤다. 팀장은 4월 1일 도착한 보고를 살펴본 뒤 4월 3일 그 완료 보고에 서명했다.',True,['done'],[4,3]),
        ('unknown_sign_day',q,'해솔 표지 교체를 마쳤다. 팀장은 4월 1일 도착한 보고를 살펴본 뒤 그 완료 보고에 서명했다.',True,['done'],None),
    ]
    results=[]
    with closing(Service(ROOT/'bundle/assets',HERE/'probe-state',search_mode='improved')) as svc:
        for n,(name,query,body,want,states,signature_day) in enumerate(cases,1):
            d=dict(text=body,metadata=dict(title='자료',category='업무',tags=[]),doc_id='local',owner_id='P01',version=n,
                   state='ready',created_at=svc.repo.now(),original_sha256='0'*64,size_bytes=1)
            svc.repo.put('documents','P01','local',d)
            rebuild(svc,d)
            resp=svc.dispatch(dict(request_id='quality09-'+name,token='synthetic-P01-token',op='search',args=dict(query=query,limit=1)))
            assert resp['ok'],resp
            data=resp['data']
            assert all(r['version']==r['indexed_version']==n for r in data['results'])
            ev=[e for r in data['results'] for e in r['evidence']]
            actual=[e['state'] for e in ev if 'state' in e]
            ok=(want is None or bool(ev)==want) and (not ev or actual==states)
            if ev and signature_day!='unasserted':
                ok=ok and ev[0].get('signature_date')==signature_day
            results.append(dict(label=name,query=query,source=body,expected_supported=want,expected_states=states,
                                actual_status=data['answer_status'],matched=ok,evidence=ev))
    return results


def gate_controls():
    manifest=read(DEV/'run-input-manifest.json')
    spec=read(ROOT/'reports/specification-09/review.json')
    audit=read(ROOT/'reports/development-audit-09.json')
    clean=deepcopy(spec)
    clean['reviewer']='simulated_validator_role_only'
    old=deepcopy(clean)
    old['approval_bindings']['paired-results.jsonl']='0'*64
    decisions=[]
    for case,r,expected in [('missing_independent_review',audit,False),('same_role',spec,False),('old_output',old,False),
                            ('valid_shape_only',clean,True)]:
        try:
            closure_seal.validate_approvals(DEV,manifest,spec,r,audit)
        except AssertionError:
            accepted=False
        else:
            accepted=True
        decisions.append(dict(case=case,accepted=accepted,matched=accepted==expected))
    return decisions

if __name__=='__main__':
    result={'public':run(),'seal_validator':gate_controls()}
    with (HERE/'probes.json').open('x', encoding='utf8') as f:json.dump(result,f,indent=2,ensure_ascii=False)
    print('public',len(result['public']),'misses',[r['label'] for r in result['public'] if not r['matched']],
          'seal',sum(r['matched'] for r in result['seal_validator']))
