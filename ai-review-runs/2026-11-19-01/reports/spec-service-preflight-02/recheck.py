"""Independent normal-API recheck of stage15 failures against held stage19."""
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
sys.dont_write_bytecode=True
REPORT=Path(__file__).resolve().parent
ROOT=REPORT.parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'service')]
from closure_artifacts import load,sha,write
from doc_service.dispatcher import Service
from doc_service.search import rebuild,explain
from doc_service.request_roles import parse_request


def main():
    held=load(ROOT/'reports/implementation-19/held-files.json')
    hashes=[{**r,'current_sha256':sha(ROOT/r['path']),
             'snapshot_sha256':sha(ROOT/'reports/implementation-19/source'/r['path'])} for r in held]
    assert all(r['current_sha256']==r['snapshot_sha256']==r['sha256'] for r in hashes)
    previous=load(ROOT/'reports/spec-service-preflight-01/probe-results.json')
    cases=[{k:r[k] for k in ('case','query','body','expected_public')} for r in previous['rows']]
    name='가람 정원 안내판 교체'
    cases += [
        {'case':'receipt_asserted_positive','query':name+'가 끝났는지 확인해 주세요.',
         'body':name+'를 마쳤다는 보고가 접수됐다.','expected_public':True},
        {'case':'receipt_denied_negative','query':name+'가 끝났는지 확인해 주세요.',
         'body':name+'를 마쳤다는 보고가 접수되지 않았다.','expected_public':False},
        {'case':'explicit_suboperation_positive','query':name+'의 안내판 부착이 끝났는지 확인해 주세요.',
         'body':name+'의 안내판 부착을 마쳤다.','expected_public':True},
        {'case':'suboperation_not_parent_completion','query':name+'가 끝났는지 확인해 주세요.',
         'body':name+'의 안내판 부착을 마쳤다.','expected_public':False},
    ]
    service=Service(ROOT/'current-dev/bundle/assets',REPORT/'state',search_mode='improved')
    rows=[]
    try:
        for index,case in enumerate(cases):
            body=case['body'];query=case['query']
            doc={'owner_id':'P01','doc_id':'case','version':1,'state':'ready','text':body,
                 'metadata':{'category':'미분류','title':'가상 경계 대조','tags':[]},
                 'created_at':service.repo.now(),'original_sha256':hashlib.sha256(body.encode()).hexdigest(),
                 'size_bytes':len(body.encode())}
            service.repo.put('documents','P01','case',doc);rebuild(service,doc)
            request={'request_id':f'postfix-{index}','token':'synthetic-P01-token','op':'search',
                     'args':{'query':query,'limit':20}}
            response=service.dispatch(request)
            assert response['ok'],response
            public=response['data']['results']
            expected_roles={'coord_plain_positive':{'work_place','responsible_person'},
                            'coord_please_positive':{'work_place','responsible_person'},
                            'coord_and_positive':{'material','background_color'}}.get(case['case'])
            actual_roles={e.get('requested_role') for r in public for e in r['evidence']}
            complete=(expected_roles<=actual_roles) if expected_roles else None
            row={**case,'request':request,'response':response,'actual_public':bool(public),
                 'presence_matched':bool(public)==case['expected_public'],
                 'expected_roles':sorted(expected_roles) if expected_roles else None,
                 'actual_roles':sorted(r for r in actual_roles if r),'complete_requested_roles':complete,
                 'explanation':explain(query,doc),'plan':asdict(parse_request(query)) if parse_request(query) else None}
            rows.append(row)
    finally:service.close()
    after=[{'path':r['path'],'sha256':sha(ROOT/r['path'])} for r in held]
    assert all(a['sha256']==b['sha256'] for a,b in zip(after,held))
    failed=[r['case'] for r in rows if not r['presence_matched'] or r['complete_requested_roles'] is False]
    report={'created_utc':datetime.now(timezone.utc).isoformat(),'reviewer':'closure_spec_19',
            'passed':not failed,'failed_cases':failed,'source_hashes':hashes,'source_hashes_after':after,
            'original_15_count':15,'additional_related_controls':4,'rows':rows,
            'fresh_semantic_contents_read':False,'formal_development_searches_executed':0,
            'scope':'Independent narrow stage19 recheck through normal dispatcher, synthetic ready input, production indexing; not a final formal development/semantic approval.'}
    write(REPORT/'recheck-result.json',report)
    print(json.dumps({'passed':report['passed'],'calls':len(rows),'failed_cases':failed,
                      'original_15_presence_matches':sum(r['presence_matched'] for r in rows[:15]),
                      'full_role_controls':[{'case':r['case'],'complete':r['complete_requested_roles']} for r in rows if r['expected_roles']]},ensure_ascii=False))


if __name__=='__main__':main()
