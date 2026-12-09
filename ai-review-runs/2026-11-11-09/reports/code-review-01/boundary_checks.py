"""Independent bounded semantic checks; no service trial and no held-out reads."""
from pathlib import Path
import hashlib, json, sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'service'))
from doc_service.search import explain

CASES = [
    ('mixed_target_before_predicate', '모란 단말 검수 완료 기록',
     '모란 단말 검수를 보류한 채 모란 펌프 검수를 완료했다.',
     {'not_state': 'supported'}),
    ('mixed_target_after_predicate', '모란 단말 검수 완료 기록',
     '모란 펌프 검수를 완료한 뒤 모란 단말 검수를 시작했다.',
     {'not_state': 'supported'}),
    ('role_must_not_erase_positive_filter', '모란 카드 요금이 승인된 초안',
     '제안 초안\n모란 카드 요금은 승인하지 않았다.',
     {'mode': 'filter', 'requirement': 'approved', 'role': 'draft', 'not_state': 'supported'}),
    ('role_must_not_erase_negative_filter', '모란 카드 요금이 승인되지 않은 초안',
     '제안 초안\n모란 카드 요금을 승인했다.',
     {'mode': 'filter', 'requirement': 'not_approved', 'role': 'draft', 'not_state': 'supported'}),
    ('last_local_state_controls_direction', '승인되지 않은 문서 말고 모란 카드 요금이 승인된 기록',
     '모란 카드 요금을 승인했다.',
     {'mode': 'filter', 'requirement': 'approved'}),
    ('compound_noun_is_not_asserted_approval', '모란 카드 요금이 승인된 기록',
     '모란 카드 요금은 승인한도 화면에서 조회한다.',
     {'not_state': 'supported'}),
    ('approval_compound_query_is_neutral', '모란 카드 승인한도 조회 방법',
     '모란 카드 승인한도 화면의 조회 방법을 기록했다.',
     {'mode': 'none', 'requirement': None}),
    ('common_completion_inquiry', '모란 단말 검수 완료됐어?',
     '모란 단말 검수는 완료되지 않았다.',
     {'mode': 'inquiry', 'requirement': None}),
    ('approval_geoya_inquiry', '모란 카드 요금이 승인된 거야?',
     '모란 카드 요금은 승인하지 않았다.',
     {'mode': 'inquiry', 'requirement': None}),
    ('approval_badatni_inquiry', '모란 카드 요금이 승인을 받았니?',
     '모란 카드 요금은 승인하지 않았다.',
     {'mode': 'inquiry', 'requirement': None}),
    ('approval_geongayo_inquiry', '모란 카드 요금이 확정된 건가요?',
     '모란 카드 요금은 확정되지 않았다.',
     {'mode': 'inquiry', 'requirement': None}),
    ('positive_scope_control', '모란 단말 검수 완료 기록',
     '모란 단말의 최종 검수를 완료했다.',
     {'mode': 'filter', 'requirement': 'done', 'state': 'supported'}),
    ('wrapped_scope_control', '모란 단말 검수 완료 기록',
     '모란 단말의 최종\n검수를 완료했다.',
     {'mode': 'filter', 'requirement': 'done', 'state': 'supported'}),
    ('inquiry_role_control', '모란 초안에서 승인 여부를 확인해줘.',
     '제안 초안\n모란 계획의 승인 여부는 결정되지 않았다.',
     {'mode': 'inquiry', 'requirement': None, 'role': 'draft'}),
]


def hashes():
    return {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in (ROOT / 'service/doc_service/search_intent.py', ROOT / 'service/doc_service/search_scope.py')}


def main():
    before = hashes()
    records = []
    for ident, query, text, expected in CASES:
        result = explain(query, {'text': text, 'metadata': {'title': '가상 업무 기록', 'category': '업무보고', 'tags': []}})
        c = result['query_constraints']
        actual = {'mode': c.get('question_mode'), 'requirement': c.get('state_requirement'),
                  'role': c.get('document_role_requirement'), 'state': result['state']['status']}
        checks = {k: actual['state'] != v if k == 'not_state' else actual[k] == v for k, v in expected.items()}
        records.append({'id': ident, 'query': query, 'text': text, 'expected': expected,
                        'actual': actual, 'checks': checks, 'passed': all(checks.values()), 'explanation': result})
    after = hashes()
    report = {'code_stable_during_check': before == after, 'reviewed_source_sha256': before,
              'total': len(records), 'passed': sum(r['passed'] for r in records), 'cases': records}
    output = Path(sys.argv[1])
    with output.open('x', encoding='utf8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(json.dumps({k: report[k] for k in ('code_stable_during_check', 'total', 'passed')}, ensure_ascii=False))
    for row in records:
        print(json.dumps({'id': row['id'], 'passed': row['passed'], 'actual': row['actual']}, ensure_ascii=False))
    raise SystemExit(0 if report['passed'] == report['total'] and report['code_stable_during_check'] else 1)


if __name__ == '__main__':
    main()
