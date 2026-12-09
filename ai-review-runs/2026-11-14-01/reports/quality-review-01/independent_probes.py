"""Review-only integration probes; no searches, fixtures, or holdout reads."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'service'))
from doc_service.search_intent import query_constraints, target_evidence
import run_comparison


def hashes():
    return {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in run_comparison.protected_code_files()}


before = json.loads((OUT / 'source-before.json').read_text(encoding='utf8'))
assert hashes() == before
Q_APPROVAL = '해뜰 안내문 배포 승인 여부'
Q_DONE = '해뜰 안내문 배포를 완료한 자료'
CASES = [
    ('reference-relative', Q_APPROVAL,
     '해뜰 안내문 배포를 참고한 바람 목록 점검은 승인됐다.', []),
    ('reference-conjunctive', Q_APPROVAL,
     '바람 목록 점검은 해뜰 안내문 배포를 참고하여 승인됐다.', []),
    ('reference-empty-head-heading', Q_APPROVAL,
     '해뜰 안내문 배포\n해뜰 안내문 배포를 인용해 승인됐다.', []),
    ('reference-alias-fallback', Q_APPROVAL,
     '해뜰 안내문 배포를 봄길이라고 부른다. 봄길을 참고한 바람 목록 점검은 승인됐다.', []),
    ('reference-adjacent-fallback', Q_DONE,
     '해뜰 안내문 배포는 열 묶음을 다룬다. 해뜰 안내문 배포를 참조하여 앞 세 묶음 배포를 완료했다.', []),
    ('reference-continuation-fallback', Q_APPROVAL,
     '해뜰 안내문 배포는 승인됐지만 바람 목록을 참고하여 승인됐다.', ['approved']),
    ('governing-relative-positive', Q_APPROVAL,
     '바람 목록 점검을 참고한 해뜰 안내문 배포는 승인됐다.', ['approved']),
    ('governing-conjunctive-positive', Q_APPROVAL,
     '해뜰 안내문 배포는 바람 목록을 참고하여 승인됐다.', ['approved']),
    ('governing-following-positive', Q_DONE,
     '바람 목록을 참고하여 해뜰 안내문 배포를 완료했다.', ['done']),
    ('report-reference-object', Q_DONE,
     '해뜰 안내문 배포를 참고한 바람 목록 점검을 마쳤다고 운영 검수자가 보고했다.', []),
    ('report-reference-head', Q_DONE,
     '바람 목록을 참고한 해뜰 안내문 배포를 마쳤다고 운영 검수자가 보고했다.', ['done']),
    ('report-suffix-role', Q_DONE,
     '해뜰 안내문 배포를 마쳤다고 운영 검수자가 보고했다.', ['done']),
    ('report-prefix-role', Q_DONE,
     '운영 검수자가 해뜰 안내문 배포를 마쳤다고 보고했다.', ['done']),
    ('report-receipt-owner', Q_DONE,
     '해뜰 안내문 배포를 마쳤다는 기록실 팀장의 보고가 접수되었다.', ['done']),
    ('report-future-tail', Q_DONE,
     '해뜰 안내문 배포를 마쳤다는 기록실 팀장의 보고가 접수될 예정이다.', ['uncertain']),
    ('report-denied-tail', Q_DONE,
     '해뜰 안내문 배포를 마쳤다고 운영 검수자가 보고하지 않았다.', ['uncertain']),
    ('report-qualification-tail', Q_DONE,
     '해뜰 안내문 배포를 마쳤다고 운영 검수자가 보고했다, 사실로 확인되지 않았다.', ['uncertain']),
    ('report-unsupported-prefix', Q_DONE,
     '가정한 검수자가 해뜰 안내문 배포를 마쳤다고 보고했다.', ['uncertain']),
    ('report-unsupported-name-cost', Q_DONE,
     '해뜰 안내문 배포를 마쳤다고 새이름 검수자가 보고했다.', ['uncertain']),
    ('report-supported-prefix-part-whole', '해뜰 안내문 열 묶음 전체 배포를 완료한 자료',
     '운영 검수자가 해뜰 안내문 열 묶음 중 앞 세 묶음 배포를 마쳤다고 보고했다.', ['done']),
]
rows = []
for name, query, body, expected in CASES:
    requirements = query_constraints(query)
    evidence = target_evidence(requirements, body)
    actual = [item['observed_state'] for item in evidence['observations']]
    ok = actual == expected
    extra = {}
    if name == 'report-supported-prefix-part-whole':
        actual_fit = [(item['fit']['status'], item['fit']['scope_relation'],
                       item['claim_scope']['quantity'], item['claim_scope']['total'])
                      for item in evidence['observations']]
        extra = {'expected_fit_scope': [['unknown', 'part_of', 3, 10]],
                 'actual_fit_scope': actual_fit}
        ok = ok and actual_fit == [('unknown', 'part_of', 3, 10)]
    rows.append({'id': name, 'query': query, 'body': body, 'expected_states': expected,
                 'actual_states': actual, 'requirements': requirements, 'evidence': evidence,
                 'passed': ok, **extra})

focus_cases = [
    ('focus-background',
     '바람 목록 점검도 기록한 운영메모에서, 해뜰 안내문 배포 승인 여부를 확인해줘.',
     False, ['해뜰', '안내문']),
    ('focus-reference-head',
     '바람 목록 점검을 참고한 해뜰 안내문 배포 승인 여부를 확인해줘.',
     False, ['해뜰', '안내문']),
    ('focus-independent-before-source',
     '바람 목록 점검 승인 여부도 확인해줘, 점검 결과를 기록한 운영메모에서, 해뜰 안내문 배포 승인 여부도 확인해줘.',
     True, []),
    ('focus-independent-quoted',
     '"바람 목록 점검 승인 여부"를 확인해줘, "해뜰 안내문 배포 승인 여부"를 확인해줘.',
     True, []),
]
for name, query, ambiguous, expected_terms in focus_cases:
    requirements = query_constraints(query)
    ok = (bool(requirements.get('focus_ambiguous')) == ambiguous
          and requirements['target_terms'] == expected_terms)
    if ambiguous:
        ok = ok and requirements['state_kind'] is None and requirements['state_requirement'] is None
    rows.append({'id': name, 'query': query, 'expected_ambiguous': ambiguous,
                 'expected_terms': expected_terms, 'requirements': requirements, 'passed': ok})

assert hashes() == before
report = {'reviewed_at_utc': datetime.now(timezone.utc).isoformat(),
          'purpose': 'Check role selection remains safe across unchanged fallback linkers and the common state parser.',
          'case_count': len(rows), 'passed_count': sum(row['passed'] for row in rows),
          'passed': all(row['passed'] for row in rows), 'cases': rows,
          'search_calls': 0, 'holdout_reads': 0, 'source_unchanged': True,
          'unsupported_name_note': 'Expected uncertain is a disclosed parser-support loss, not source-truth uncertainty.'}
with (OUT / 'independent-probes.json').open('x', encoding='utf8') as stream:
    json.dump(report, stream, ensure_ascii=False, indent=2)
    stream.write('\n')
print(json.dumps({key: report[key] for key in ('case_count', 'passed_count', 'passed', 'source_unchanged')}))
for row in rows:
    if not row['passed']:
        print(json.dumps(row, ensure_ascii=False))
raise SystemExit(0 if report['passed'] else 1)
