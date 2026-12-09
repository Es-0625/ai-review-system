"""Repeat the 06 cases and check approval uncertainty and independent causal subjects on 07."""
from contextlib import closing
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEV = ROOT / 'reports/development-07'
SNAP = DEV / 'code-snapshot'
sys.path[:0] = [str(SNAP / 'service'), str(SNAP)]
from doc_service.dispatcher import Service
from doc_service.search import rebuild
import closure_artifacts
import closure_seal


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def hash_file(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def positive_states(name):
    if name=='unfinished_control':
        return ['not_done']
    if name=='same_reason_control':
        return ['not_approved']
    if name=='approved_control':
        return ['approved']
    return ['done']


def probes():
    prior=load(HERE.parent/'quality-06/probes.json')['service']
    rows=[(r['label'],r['query'],r['body'],r['expected_supported'],
           positive_states(r['label']) if r['expected_supported'] else []) for r in prior]
    q='해솔 표지 교체가 승인됐나요?'
    why='해솔 표지 교체를 불허한 이유는 무엇인가요?'
    rows.extend([
        ('unknown_grant',q,'해솔 표지 교체를 승인했는지는 확인할 수 없었다.',None,['uncertain']),
        ('unknown_refusal',q,'해솔 표지 교체가 반려됐는지 확인할 수 없었다.',None,['uncertain']),
        ('other_causal_subject',why,'해솔 표지 교체를 불허했다. 창고를 닫은 것은 전기 고장 때문이었다.',False,[]),
        ('linked_causal_subject',why,'해솔 표지 교체를 불허했다. 그 이유는 안전 점검표가 빠졌기 때문이다.',True,['not_approved']),
    ])
    records=[]
    with closing(Service(ROOT/'bundle/assets', HERE/'probe-state',search_mode='improved')) as svc:
        for n,(name,query,body,expected,states) in enumerate(rows,1):
            doc=dict(text=body,metadata=dict(title='자료',category='업무',tags=[]),doc_id='local',owner_id='P01',
                     version=n,state='ready',created_at=svc.repo.now(),original_sha256='0'*64,size_bytes=1)
            svc.repo.put('documents','P01','local',doc)
            rebuild(svc,doc)
            r=svc.dispatch(dict(request_id='quality07-'+name,token='synthetic-P01-token',op='search',args=dict(query=query,limit=1)))
            assert r['ok'],r
            data=r['data']
            assert all(x['version']==x['indexed_version']==n for x in data['results'])
            ev=[e for x in data['results'] for e in x['evidence']]
            actual=[e['state'] for e in ev if 'state' in e]
            good=(expected is None or bool(data['results'])==expected) and (
                not data['results'] or actual==states)
            records.append(dict(label=name,query=query,body=body,status=data['answer_status'],expected_supported=expected,
                                acceptable_states=states,actual_states=actual,matched=good,evidence=ev))
    return records


def check_seal():
    manifest=load(DEV/'run-input-manifest.json')
    spec=load(ROOT/'reports/specification-07/review.json')
    audit=load(ROOT/'reports/development-audit-07.json')
    clean=deepcopy(spec)
    clean['reviewer']='simulated_distinct_reviewer_for_validator_control'
    old=load(ROOT/'reports/quality-06/review.json')
    old['passed']=True
    stale=deepcopy(clean)
    stale['approval_bindings']['paired-results.jsonl']='0'*64
    out=[]
    with patch.object(closure_artifacts,'ROOT',SNAP):
        for label,case,expected in [('real_development_audit_as_reviewer',audit,False),
                                    ('old_candidate_review_as_passing',old,False),('same_reviewer',spec,False),
                                    ('stale_pair',stale,False),('validator_shape_positive',clean,True)]:
            try:
                closure_seal.validate_approvals(DEV,manifest,spec,case,audit)
            except AssertionError as exc:
                outcome,reason=False,str(exc)
            else:
                outcome,reason=True,None
            out.append(dict(label=label,expected=expected,observed=outcome,matched=outcome==expected,reason=reason))
    return out

if __name__=='__main__':
    result={'service':probes(),'in_memory_approval_controls':check_seal()}
    with (HERE/'probes.json').open('x',encoding='utf8') as f:
        json.dump(result,f,ensure_ascii=False,indent=2)
    print({'service':len(result['service']),'service_misses':[x['label'] for x in result['service'] if not x['matched']],
           'seal_matches':sum(x['matched'] for x in result['in_memory_approval_controls'])})
