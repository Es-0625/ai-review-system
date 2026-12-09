"""Independent held-service boundaries through the normal search dispatcher."""
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
REPORT = Path(__file__).resolve().parent
ROOT = REPORT.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT/'service')]
from closure_artifacts import load, sha, write
from doc_service.dispatcher import Service
from doc_service.request_roles import parse_request
from doc_service.search import explain, rebuild
from doc_service.source_facts import read_facts


def main():
    held = load(ROOT/'reports/implementation-15/held-files.json')
    hashes = [{'path': r['path'], 'sha256': sha(ROOT/r['path']),
               'expected_sha256': r['sha256'],
               'snapshot_sha256': sha(ROOT/'reports/implementation-15/source'/r['path'])} for r in held]
    assert all(r['sha256'] == r['expected_sha256'] == r['snapshot_sha256'] for r in hashes)
    name = '가람 정원 안내판 교체'
    work = name+'를 마쳤다고 보고했다. 교체한 장소는 북쪽 벽이다.'
    person = ' 현장 작업 담당자는 윤하늘이다.'
    full = name+'를 허가했다. 안내판은 합판으로 만들고 노란색 바탕을 쓰기로 했다.'
    color = name+'를 허가했다. 안내판은 노란색 바탕을 쓰기로 했다.'
    cases = [
        ('coord_plain_positive', name+'에서 실제 교체 장소와 담당자의 이름을 알려 주세요.', work+person, True),
        ('coord_plain_missing_person', name+'에서 실제 교체 장소와 담당자의 이름을 알려 주세요.', work, False),
        ('coord_please_positive', name+'에서 실제 교체 장소와 담당자의 이름은 무엇인가요?', work+person, True),
        ('coord_please_missing_person', name+'에서 실제 교체 장소와 담당자의 이름은 무엇인가요?', work, False),
        ('coord_and_positive', name+'에서 안내판 재료 및 바탕색은 각각 무엇인가요?', full, True),
        ('coord_and_missing_material', name+'에서 안내판 재료 및 바탕색은 각각 무엇인가요?', color, False),
        ('coord_unknown_missing', name+'에서 실제 교체 장소와 담당 부서의 연락처를 알려 주세요.', work, False),
        ('single_clause_owner_positive', name+'가 끝났는지 확인해 주세요.', name+'를 논의했고 '+name+'를 마쳤다.', True),
        ('single_clause_other_work', name+'가 끝났는지 확인해 주세요.', name+'를 논의했지만 바다 마당 안내판 교체를 마쳤다.', False),
        ('separate_clause_other_control', name+'가 끝났는지 확인해 주세요.', name+'를 논의했다. 바다 마당 안내판 교체를 마쳤다.', False),
        ('report_asserted_control', name+'가 끝났는지 확인해 주세요.', name+'를 마쳤다고 보고했다.', True),
        ('report_negated', name+'가 끝났는지 확인해 주세요.', name+'를 마쳤다고 보고하지 않았다.', False),
        ('report_false', name+'가 끝났는지 확인해 주세요.', name+'를 마쳤다는 말은 사실이 아니다.', False),
        ('report_future_control', name+'가 끝났는지 확인해 주세요.', name+'를 마쳤다고 보고할 예정이다.', False),
        ('same_work_subtask_false', name+'가 끝났는지 확인해 주세요.', name+'의 논의를 마쳤다.', False),
    ]
    state = REPORT/'state'
    assert not state.exists()
    service = Service(ROOT/'current-dev/bundle/assets', state, search_mode='improved')
    rows = []
    try:
        for index, (label, query, body, expected) in enumerate(cases):
            doc = {'owner_id':'P01','doc_id':'case','version':1,'state':'ready','text':body,
                   'metadata':{'category':'미분류','title':'가상 경계 대조','tags':[]},
                   'created_at':service.repo.now(), 'original_sha256':hashlib.sha256(body.encode()).hexdigest(),
                   'size_bytes':len(body.encode())}
            service.repo.put('documents','P01','case',doc)
            rebuild(service, doc)
            request = {'request_id':f'spec-boundary-{index}', 'token':'synthetic-P01-token',
                       'op':'search', 'args':{'query':query,'limit':20}}
            response = service.dispatch(request)
            assert response['ok'], response
            explanation = explain(query, doc)
            actual = bool(response['data']['results'])
            row = {'case':label, 'query':query, 'body':body, 'expected_public':expected,
                   'actual_public':actual, 'passed':actual==expected, 'request':request,
                   'response':response, 'explanation':explanation,
                   'request_plan':asdict(parse_request(query)) if parse_request(query) else None,
                   'source_facts':asdict(read_facts(body))}
            rows.append(row)
    finally:
        service.close()
    after = [{'path':r['path'],'sha256':sha(ROOT/r['path'])} for r in held]
    assert all(a['sha256']==b['sha256'] for a,b in zip(after,hashes))
    write(REPORT/'probe-results.json', {'created_utc':datetime.now(timezone.utc).isoformat(),
          'reviewer':'closure_spec_19','fresh_semantic_contents_read':False,
          'setup':'Synthetic ready document inserted only in isolated review DB; real production rebuild and normal Service.dispatch search. No parser or dispatcher mocking; PDF ingest not retested.',
          'held_source_hashes':hashes, 'source_hashes_after':after, 'rows':rows,
          'calls':len(rows),'failed_cases':[r['case'] for r in rows if not r['passed']],
          'scope':'Targeted independent synthetic service preflight; not formal development or holdout evaluation.'})
    print(json.dumps({'calls':len(rows),'passed':sum(r['passed'] for r in rows),
                      'failed':[{ 'case':r['case'], 'actual_public':r['actual_public'],
                                  'decision':r['response']['data']['answer_status']} for r in rows if not r['passed']]},ensure_ascii=False))


if __name__ == '__main__':
    main()
