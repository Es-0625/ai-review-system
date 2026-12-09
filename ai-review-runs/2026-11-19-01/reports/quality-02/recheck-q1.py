"""Recheck the unchanged original Q1 cases plus six scoped source/argument controls."""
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
from closure_artifacts import code_files
from doc_service.dispatcher import Service
from doc_service.search import rebuild
from doc_service.request_roles import parse_request
from doc_service.source_facts import read_facts


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text('utf-8'))


def validate_spans(body, value):
    if isinstance(value, dict):
        if {'start', 'end', 'quote'} <= set(value):
            if body[value['start']:value['end']] != value['quote']:
                return False
        return all(validate_spans(body, child) for child in value.values())
    if isinstance(value, (tuple, list)):
        return all(validate_spans(body, child) for child in value)
    return True


def main():
    original_path = ROOT / 'reports/quality-01/public-boundaries-01.json'
    original_sha = sha(original_path)
    assert original_sha == 'abd1e59028871f77eda9b83ecfb47293416adf509359488f8d6dddd3859f798f'
    original = load(original_path)
    specification = ROOT / 'reports/specification-02/review.json'
    assert sha(specification) == 'b85ece7aba4d34690e3cc5de046b9cdb75a0b18df1ec9a7ec58cfcf4de9f33b5'
    expected = load(specification)['approval_bindings']['code_sha256']
    before = {path.relative_to(ROOT).as_posix(): sha(path) for path in code_files(ROOT)}
    assert before == expected and len(before) == 144
    for held in load(ROOT / 'reports/implementation-24/held-files.json'):
        assert before[held['path']] == held['sha256']
        assert sha(ROOT / 'reports/implementation-24/source' / held['path']) == held['sha256']

    cases = [{key: row[key] for key in ('case', 'query', 'body', 'expected_public')}
             for row in original['rows']]
    expected_state = {'direct_parent_positive': ('done', '수리'),
                      'nominal_child_positive': ('done', '부착')}
    for case in cases:
        case['origin'] = 'unchanged_quality01_original'
        if case['case'] in expected_state:
            case['expected_state'], case['expected_operation'] = expected_state[case['case']]
        elif case['case'] == 'nominal_child_date_positive':
            case['expected_date'] = [5, 3]

    project = '청명 온실 창틀 수리'
    child = project + '의 보호판 부착'
    cases.extend([
        {'case': 'parent_light_noun_positive',
         'query': project + ' 작업이 끝났는지 확인해 주세요.',
         'body': project + ' 작업을 마쳤다.', 'expected_public': True,
         'expected_state': 'done', 'expected_operation': '수리'},
        {'case': 'child_business_noun_positive',
         'query': child + ' 업무가 끝났는지 확인해 주세요.',
         'body': child + ' 업무를 마쳤다.', 'expected_public': True,
         'expected_state': 'done', 'expected_operation': '부착'},
        {'case': 'child_business_noun_not_parent_noun',
         'query': project + ' 업무가 끝났는지 확인해 주세요.',
         'body': child + ' 업무를 마쳤다.', 'expected_public': False},
        {'case': 'explicit_unknown_operation_not_parent_state',
         'query': project + '가 끝났는지 확인해 주세요.',
         'body': project + '의 보호판 코팅 작업을 마쳤다.', 'expected_public': False},
        {'case': 'explicit_unknown_operation_not_parent_date',
         'query': project + '가 실제로 끝난 날짜는 언제인가요?',
         'body': project + '의 보호판 코팅 작업을 5월 3일 마쳤다.', 'expected_public': False},
        {'case': 'child_business_negative_fact_positive',
         'query': child + ' 업무가 끝났는지 확인해 주세요.',
         'body': child + ' 업무를 마치지 못했다.', 'expected_public': True,
         'expected_state': 'not_done', 'expected_operation': '부착'},
    ])
    state = REPORT / 'q1-state'
    output = REPORT / 'q1-recheck.json'
    assert not state.exists() and not output.exists()
    service = Service(ROOT / 'current-dev/bundle/assets', state, search_mode='improved')
    rows = []
    try:
        for index, case in enumerate(cases):
            case.setdefault('origin', 'independent_changed_boundary_control')
            body = case['body']
            document = {'owner_id': 'P01', 'doc_id': 'quality-case', 'version': 1,
                        'state': 'ready', 'text': body,
                        'metadata': {'category': '미분류', 'title': '가상 품질 대조', 'tags': []},
                        'created_at': service.repo.now(),
                        'original_sha256': hashlib.sha256(body.encode()).hexdigest(),
                        'size_bytes': len(body.encode())}
            service.repo.put('documents', 'P01', 'quality-case', document)
            rebuild(service, document)
            request = {'request_id': f'quality02-{index}', 'token': 'synthetic-P01-token',
                       'op': 'search', 'args': {'query': case['query'], 'limit': 20}}
            response = service.dispatch(request)
            assert response['ok'], response
            public = response['data']['results']
            evidence = [item for row in public for item in row['evidence']]
            checks = {'public_presence': bool(public) == case['expected_public'],
                      'exact_public_spans': validate_spans(body, evidence)}
            if 'expected_state' in case:
                checks['public_state_and_operation'] = any(
                    item.get('state') == case['expected_state']
                    and item.get('operation') == case['expected_operation']
                    and item.get('work_operation') == case['expected_operation']
                    for item in evidence)
            if 'expected_date' in case:
                checks['public_work_date'] = any(
                    item.get('requested_role') == 'work_date'
                    and item.get('date_role') == 'performed'
                    and tuple(item.get('value', ())) == tuple(case['expected_date'])
                    for item in evidence)
            plan = parse_request(case['query'])
            facts = asdict(read_facts(body))
            if case['case'].startswith('explicit_unknown_operation'):
                checks['unknown_not_implicit'] = any(
                    fact['role'] == 'completion' and fact['operation'] is None for fact in facts['facts'])
            rows.append({**case, 'request': request, 'response': response,
                         'checks': checks, 'passed': all(checks.values()),
                         'request_plan': asdict(plan) if plan else None, 'source_facts': facts})
    finally:
        service.close()
    after = {path.relative_to(ROOT).as_posix(): sha(path) for path in code_files(ROOT)}
    assert before == after and sha(original_path) == original_sha
    result = {
        'reviewer': 'closure_quality_19', 'created_utc': datetime.now(timezone.utc).isoformat(),
        'passed': all(row['passed'] for row in rows),
        'calls': len(rows), 'original_cases': 6, 'additional_changed_boundary_cases': 6,
        'failed_cases': [row['case'] for row in rows if not row['passed']],
        'code_sha256': before, 'source_unchanged_before_after': True,
        'original_input_path': str(original_path.relative_to(ROOT)), 'original_input_sha256': original_sha,
        'specification_path': str(specification.relative_to(ROOT)), 'specification_sha256': sha(specification),
        'method': 'Production rebuild and Service.dispatch with synthetic ready documents in quality02-only state; no mocks, no full suite/development rerun, no PDF-ingest claim.',
        'actual_fresh_searches': 0, 'actual_fresh_audits': 0, 'fresh_holdout_semantics_read': False,
        'rows': rows,
    }
    with output.open('x', encoding='utf-8') as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    print(json.dumps({'passed': result['passed'], 'matched': sum(row['passed'] for row in rows),
                      'calls': len(rows), 'failed': result['failed_cases'], 'sha256': sha(output)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
