"""Independent narrow Q1 recheck on held stage24 through the normal search API."""
from datetime import datetime,timezone
from dataclasses import asdict
import hashlib,json,sys
from pathlib import Path
REPORT=Path(__file__).resolve().parent
ROOT=REPORT.parents[1]
sys.dont_write_bytecode=True
sys.path[:0]=[str(ROOT),str(ROOT/'service')]
from closure_artifacts import load,sha,write,code_files
from doc_service.dispatcher import Service
from doc_service.search import rebuild,explain
from doc_service.source_facts import read_facts

def main():
    held=load(ROOT/'reports/implementation-24/held-files.json')
    code={p.relative_to(ROOT).as_posix():sha(p) for p in code_files(ROOT)}
    old=load(ROOT/'reports/specification-01/review.json')['approval_bindings']['code_sha256']
    assert set(code)==set(old) and len(code)==144
    assert all(code[r['path']]==r['sha256']==sha(ROOT/'reports/implementation-24/source'/r['path']) for r in held)
    changes=[{'path':p,'before_sha256':old[p],'after_sha256':h} for p,h in code.items() if old[p]!=h]
    assert {r['path'] for r in changes}=={'service/doc_service/request_roles.py','service/doc_service/source_facts.py','tests/test_request_facts.py'}
    prior=load(ROOT/'reports/quality-01/public-boundaries-01.json')
    cases=[{k:r[k] for k in ('case','query','body','expected_public')} for r in prior['rows']]
    assert len(cases)==6
    project='청명 온실 창틀 수리'
    cases += [
      {'case':'business_noun_child_positive','query':project+'의 보호판 세척 업무가 끝났는지 확인해 주세요.',
       'body':project+'의 보호판 세척 업무를 마쳤다.','expected_public':True,'expected_operation':'세척'},
      {'case':'business_noun_not_parent','query':project+'가 끝났는지 확인해 주세요.',
       'body':project+'의 보호판 세척 업무를 마쳤다.','expected_public':False},
      {'case':'direct_parent_business_noun_positive','query':project+' 업무가 끝났는지 확인해 주세요.',
       'body':project+' 업무를 마쳤다.','expected_public':True,'expected_operation':'수리'},
      {'case':'explicit_unknown_operation_not_parent','query':project+'가 끝났는지 확인해 주세요.',
       'body':project+'의 보호판 코팅 작업을 마쳤다.','expected_public':False},
      {'case':'explicit_unknown_operation_date_not_parent','query':project+'가 실제로 끝난 날짜는 언제인가요?',
       'body':project+'의 보호판 코팅 작업을 5월 3일 마쳤다.','expected_public':False},
      {'case':'restrictive_child_work_not_parent','query':project+'가 끝났는지 확인해 주세요.',
       'body':project+'의 보호판 부착 작업만을 마쳤다.','expected_public':False},
    ]
    positive_checks={'direct_parent_positive':('state','done','수리'),
      'nominal_child_positive':('state','done','부착'),'nominal_child_date_positive':('date',[5,3],None)}
    service=Service(ROOT/'current-dev/bundle/assets',REPORT/'state',search_mode='improved')
    output=[]
    try:
        for i,case in enumerate(cases):
            body=case['body']
            doc={'owner_id':'P01','doc_id':'spec-q1','version':1,'state':'ready','text':body,
                 'metadata':{'category':'미분류','title':'가상 명세 경계 대조','tags':[]},
                 'created_at':service.repo.now(),'original_sha256':hashlib.sha256(body.encode()).hexdigest(),'size_bytes':len(body.encode())}
            service.repo.put('documents','P01','spec-q1',doc);rebuild(service,doc)
            req={'request_id':f'spec-q1-{i}','token':'synthetic-P01-token','op':'search','args':{'query':case['query'],'limit':20}}
            response=service.dispatch(req);assert response['ok']
            results=response['data']['results'];ev=[e for r in results for e in r['evidence']]
            facts=asdict(read_facts(body))
            matched=bool(results)==case['expected_public']
            if matched and 'expected_operation' in case:
                matched=any(e.get('operation')==case['expected_operation'] and e.get('state')=='done' for e in ev)
            check=positive_checks.get(case['case'])
            if matched and check:
                kind,value,op=check
                matched=any((e.get('state')==value and e.get('operation')==op) if kind=='state'
                            else (e.get('requested_role')=='work_date' and e.get('value',e.get('date_value'))==value) for e in ev)
            output.append({**case,'request':req,'response':response,'source_facts':facts,
                'explanation':explain(case['query'],doc),'passed':matched})
    finally:service.close()
    assert code=={p.relative_to(ROOT).as_posix():sha(p) for p in code_files(ROOT)}
    result={'created_utc':datetime.now(timezone.utc).isoformat(),'reviewer':'closure_spec_19',
      'passed':all(r['passed'] for r in output),'failed_cases':[r['case'] for r in output if not r['passed']],
      'calls':len(output),'changed_source_hashes':changes,'code_sha256':code,'code_unchanged_after':True,
      'original_quality_repro_sha256':sha(ROOT/'reports/quality-01/public-boundaries-01.json'),
      'fresh_holdout_semantics_read':False,'formal_development_searches':0,'rows':output}
    write(REPORT/'recheck-result.json',result)
    print(json.dumps({'passed':result['passed'],'calls':len(output),'failed_cases':result['failed_cases'],
                     'sha256':sha(REPORT/'recheck-result.json')},ensure_ascii=False))

if __name__=='__main__':main()
