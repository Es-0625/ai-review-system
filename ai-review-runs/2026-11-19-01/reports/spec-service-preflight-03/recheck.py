"""Narrow independent stage22 operation-binding check through normal API."""
from datetime import datetime,timezone
import hashlib,json
from pathlib import Path
import sys
sys.dont_write_bytecode=True
REPORT=Path(__file__).resolve().parent
ROOT=REPORT.parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'service')]
from closure_artifacts import load,sha,write
from doc_service.dispatcher import Service
from doc_service.search import rebuild,explain
from doc_service.source_facts import read_facts
from dataclasses import asdict


def main():
    held=load(ROOT/'reports/implementation-22/held-files.json')
    hashes=[{**r,'current_sha256':sha(ROOT/r['path']),
             'snapshot_sha256':sha(ROOT/'reports/implementation-22/source'/r['path'])} for r in held]
    assert all(r['sha256']==r['current_sha256']==r['snapshot_sha256'] for r in hashes)
    prior=load(ROOT/'reports/spec-service-preflight-02/recheck-result.json')
    cases=[{k:r[k] for k in ('case','query','body','expected_public')} for r in prior['rows']
           if r['case'] in ('explicit_suboperation_positive','suboperation_not_parent_completion')]
    name='가람 정원 안내판 교체'
    cases.extend([
        {'case':'parent_direct_positive','query':name+'가 끝났는지 확인해 주세요.',
         'body':name+'를 마쳤다.','expected_public':True},
        {'case':'child_negative_not_parent','query':name+'가 끝났는지 확인해 주세요.',
         'body':name+'의 안내판 부착을 마치지 못했다.','expected_public':False},
        {'case':'child_date_positive','query':name+'의 안내판 부착이 실제로 끝난 날짜는 언제인가요?',
         'body':name+'의 안내판 부착을 5월 3일 마쳤다.','expected_public':True},
        {'case':'child_date_not_parent','query':name+'가 실제로 끝난 날짜는 언제인가요?',
         'body':name+'의 안내판 부착을 5월 3일 마쳤다.','expected_public':False},
    ])
    service=Service(ROOT/'current-dev/bundle/assets',REPORT/'state',search_mode='improved')
    rows=[]
    try:
        for index,case in enumerate(cases):
            body=case['body']
            doc={'owner_id':'P01','doc_id':'case','version':1,'state':'ready','text':body,
                 'metadata':{'category':'미분류','title':'가상 경계 대조','tags':[]},
                 'created_at':service.repo.now(),'original_sha256':hashlib.sha256(body.encode()).hexdigest(),
                 'size_bytes':len(body.encode())}
            service.repo.put('documents','P01','case',doc);rebuild(service,doc)
            req={'request_id':f'operation-{index}','token':'synthetic-P01-token','op':'search',
                 'args':{'query':case['query'],'limit':20}}
            res=service.dispatch(req);assert res['ok'],res
            rows.append({**case,'request':req,'response':res,
                         'matched':bool(res['data']['results'])==case['expected_public'],
                         'explanation':explain(case['query'],doc),'source_facts':asdict(read_facts(body))})
    finally:service.close()
    assert all(sha(ROOT/r['path'])==r['sha256'] for r in held)
    result={'created_utc':datetime.now(timezone.utc).isoformat(),'reviewer':'closure_spec_19',
            'passed':all(r['matched'] for r in rows),'failed_cases':[r['case'] for r in rows if not r['matched']],
            'source_hashes':hashes,'source_unchanged':True,'rows':rows,
            'fresh_semantic_contents_read':False,'formal_development_searches_executed':0,
            'scope':'S4b and the changed operation binding, including its added date-fact filtering; not final semantic approval.'}
    write(REPORT/'recheck-result.json',result)
    print(json.dumps({'passed':result['passed'],'matched':sum(r['matched'] for r in rows),
                      'total':len(rows),'failed':result['failed_cases']},ensure_ascii=False))


if __name__=='__main__':main()
