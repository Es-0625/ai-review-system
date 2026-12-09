"""Use immutable 12 to replay previous probes and isolate clock-qualified signing/work-date pairs."""
from contextlib import closing
from copy import deepcopy
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
DEV=ROOT/'reports/development-12'
SNAP=DEV/'code-snapshot'
sys.path[:0]=[str(SNAP/'service'),str(SNAP)]
from doc_service.dispatcher import Service
from doc_service.search import rebuild
import closure_seal

def read(path):
    return json.loads(path.read_text(encoding='utf8'))

def inputs():
    cases=[]
    for x in read(ROOT/'reports/quality-09/probes.json')['public']:
        label=x['label']
        fields={'signature_date':[4,3]} if label in ('requested_sign_day_correct','requested_work_day_correct','signature_own_date') else {}
        if label=='unknown_sign_day':
            fields={'signature_date':None}
        cases.append(('historical-quality',label,x['query'],x['source'],x['expected_supported'],x['expected_states'],fields))
    for x in read(ROOT/'reports/date-binding-review-10/probes.json'):
        cases.append(('historical-date',x['label'],x['query'],x['source'],x['expect_support'],None,x['expected_fields']))
    base='물빛 책 회수 인수 일지에서 담당자가 {}서명한 날짜와 실제 책을 거둔 날짜를 알려주세요.'
    header='물빛 책 회수 인수 일지이다. '
    work='4월 1일 물빛 책 회수를 마쳤다. '
    sign='4월 3일 오전 8시 5분에 담당자가 그 회수 보고에 서명했다.'
    variants={'true_pair':(work+sign,True),'denied_signature':(work+sign.replace('서명했다','서명하지 않았다'),False),
              'other_document':(work+sign.replace('그 회수 보고에','출석부에'),False),
              'question_work':(work.replace('마쳤다.','마쳤나요?')+sign,False)}
    for t,clock in [('time','오전 8시 5분에 '),('plain','')]:
        for lab,(b,want) in variants.items():
            cases.append(('governed-role-pair',t+'_'+lab,base.format(clock),header+b,want,None,{}))
    return cases

def public():
    rows=[]
    # A fresh isolated actor state for each batch keeps every comparison inside normal quota.
    all_cases=inputs()
    for group in dict.fromkeys(x[0] for x in all_cases):
        with closing(Service(ROOT/'bundle/assets',HERE/('probe-state-'+group),search_mode='improved')) as svc:
            for n,(g,label,q,b,w,states,fields) in enumerate([r for r in all_cases if r[0]==group],1):
                doc=dict(doc_id='local',owner_id='P01',version=n,state='ready',created_at=svc.repo.now(),
                         text=b,metadata=dict(title='자료',category='업무',tags=[]),original_sha256='0'*64,size_bytes=1)
                svc.repo.put('documents','P01','local',doc)
                rebuild(svc,doc)
                req=dict(request_id='quality12-'+label,op='search',token='synthetic-P01-token',args=dict(query=q,limit=1))
                res=json.loads(json.dumps(svc.dispatch(req),ensure_ascii=False))
                assert res['ok'], res
                data=res['data']
                assert all(x['version']==x['indexed_version']==n for x in data['results'])
                ev=[e for x in data['results'] for e in x['evidence']]
                ok=(w is None or bool(ev)==w) and (not ev or states is None or [e['state'] for e in ev if 'state' in e]==states)
                ok=ok and (not fields or bool(ev) and all(ev[0].get(k)==v for k,v in fields.items()))
                rows.append(dict(group=g,label=label,query=q,source=b,expected=w,actual=data['answer_status'],matched=ok,evidence=ev))
    return rows

def seals():
    manifest=read(DEV/'run-input-manifest.json')
    spec=read(ROOT/'reports/specification-12/review.json')
    audit=read(ROOT/'reports/development-audit-12.json')
    good=deepcopy(spec)
    good['reviewer']='simulated_shape_positive_only'
    stale=deepcopy(good)
    stale['approval_bindings']['paired-results.jsonl']='0'*64
    results=[]
    for name,obj,expect in [('nonreview',audit,False),('same_reviewer',spec,False),('stale',stale,False),('valid_shape',good,True)]:
        try:
            closure_seal.validate_approvals(DEV,manifest,spec,obj,audit)
        except AssertionError:
            got=False
        else:
            got=True
        results.append(dict(label=name,expected=expect,actual=got,matched=got==expect))
    return results

if __name__=='__main__':
    r={'public':public(),'seal_controls':seals()}
    with (HERE/'probes.json').open('x',encoding='utf8') as f:json.dump(r,f,indent=2,ensure_ascii=False)
    print({g:(sum(x['matched'] for x in r['public'] if x['group']==g),sum(x['group']==g for x in r['public'])) for g in {x['group'] for x in r['public']}})
    print('mismatches',[x['label'] for x in r['public'] if not x['matched']])
