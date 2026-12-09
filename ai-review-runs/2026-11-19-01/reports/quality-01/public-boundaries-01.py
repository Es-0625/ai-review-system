"""Independent quality check of the last changed completion-operation boundary."""
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
REPORT = Path(__file__).resolve().parent
ROOT = REPORT.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'service')]
from doc_service.dispatcher import Service
from doc_service.search import rebuild, explain
from doc_service.request_roles import parse_request
from doc_service.source_facts import read_facts


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    approval_path = ROOT / 'reports/specification-01/review.json'
    approval = json.loads(approval_path.read_text('utf-8'))
    expected = approval['approval_bindings']['code_sha256']
    before = {name: sha(ROOT / name) for name in expected}
    assert before == expected
    project = '청명 온실 창틀 수리'
    parent_query = project + '가 끝났는지 확인해 주세요.'
    child_query = project + '의 보호판 부착이 끝났는지 확인해 주세요.'
    child_body = project + '의 보호판 부착 작업을 마쳤다.'
    cases = [
        ('direct_parent_positive', parent_query, project + '를 마쳤다.', True),
        ('nominal_child_positive', child_query, child_body, True),
        ('nominal_child_not_parent', parent_query, child_body, False),
        ('nominal_child_negative_not_parent', parent_query,
         project + '의 보호판 부착 작업을 마치지 못했다.', False),
        ('nominal_child_date_positive', project + '의 보호판 부착이 실제로 끝난 날짜는 언제인가요?',
         project + '의 보호판 부착 작업을 5월 3일 마쳤다.', True),
        ('nominal_child_date_not_parent', project + '가 실제로 끝난 날짜는 언제인가요?',
         project + '의 보호판 부착 작업을 5월 3일 마쳤다.', False),
    ]
    state = REPORT / 'public-boundaries-01-state'
    assert not state.exists()
    output = REPORT / 'public-boundaries-01.json'
    assert not output.exists()
    service = Service(ROOT / 'current-dev/bundle/assets', state, search_mode='improved')
    rows = []
    try:
        for index, (label, query, body, expected_public) in enumerate(cases):
            document = {
                'owner_id': 'P01', 'doc_id': 'quality-case', 'version': 1,
                'state': 'ready', 'text': body,
                'metadata': {'category': '미분류', 'title': '가상 품질 대조', 'tags': []},
                'created_at': service.repo.now(),
                'original_sha256': hashlib.sha256(body.encode()).hexdigest(),
                'size_bytes': len(body.encode()),
            }
            service.repo.put('documents', 'P01', 'quality-case', document)
            rebuild(service, document)
            request = {'request_id': f'quality-final-operation-{index}',
                       'token': 'synthetic-P01-token', 'op': 'search',
                       'args': {'query': query, 'limit': 20}}
            response = service.dispatch(request)
            assert response['ok'], response
            actual_public = bool(response['data']['results'])
            plan = parse_request(query)
            rows.append({
                'case': label, 'query': query, 'body': body,
                'expected_public': expected_public, 'actual_public': actual_public,
                'passed': actual_public == expected_public,
                'request': request, 'response': response,
                'explanation': explain(query, document),
                'request_plan': asdict(plan) if plan else None,
                'source_facts': asdict(read_facts(body)),
            })
    finally:
        service.close()
    after = {name: sha(ROOT / name) for name in expected}
    assert before == after
    result = {
        'reviewer': 'closure_quality_19',
        'created_utc': datetime.now(timezone.utc).isoformat(),
        'specification_review_sha256': sha(approval_path),
        'code_sha256': before, 'code_unchanged_after': before == after,
        'passed': all(row['passed'] for row in rows),
        'calls': len(rows), 'failed_cases': [row['case'] for row in rows if not row['passed']],
        'fresh_holdout_semantics_read': False,
        'formal_development_searches': 0, 'actual_fresh_searches': 0, 'actual_fresh_audits': 0,
        'method': 'Synthetic ready documents only in this report state; actual production rebuild and Service.dispatch. No parser or dispatcher mocks. No PDF ingest claim.',
        'rows': rows,
    }
    with output.open('x', encoding='utf-8') as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    print(json.dumps({'passed': result['passed'], 'matched': sum(row['passed'] for row in rows),
                      'calls': len(rows), 'failed_cases': result['failed_cases'],
                      'result_sha256': sha(output)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
