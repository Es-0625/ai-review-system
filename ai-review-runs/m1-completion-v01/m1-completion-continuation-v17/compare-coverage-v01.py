"""Describe comparison coverage after termination; preserve all original judgments."""
from pathlib import Path
from collections import defaultdict, Counter
import hashlib
import json
import sys

H = Path(__file__).resolve().parent
W = H.parents[2]

def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))

def availability(members):
    ordered = sorted(members, key=lambda r: r['repeat'])
    counts = [len(r.get('reviews', [])) for r in ordered]
    valid = len(ordered) == 3 and [r['repeat'] for r in ordered] == [1, 2, 3] and all(r['status'] == 'valid' for r in ordered)
    checkpoints = [[v['checkpoint_ids'] for v in r.get('reviews', [])] for r in ordered]
    same = valid and len({canonical(v) for v in checkpoints}) == 1
    if not valid:
        kind = 'insufficient_valid_repetitions'
    elif all(n == 0 for n in counts):
        kind = 'no_final_reviews'
    elif any(n == 0 for n in counts):
        kind = 'mixed_report_presence'
    elif not same:
        kind = 'different_review_checkpoint_sets'
    else:
        kind = 'three_reports_at_matching_checkpoints'
    return {'coverage': kind, 'review_counts': counts, 'matching_checkpoint_sets': same,
            'three_valid_repetitions': valid,
            'review_judgments_available_for_comparison': kind == 'three_reports_at_matching_checkpoints'}

def put(name, value):
    with (H / name).open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

def reference(path):
    path = path.resolve()
    raw = path.read_bytes()
    return {'path': path.relative_to(W).as_posix(), 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}

def bound(ref):
    raw = Path(ref['record_ref']).read_bytes()
    assert len(raw) == ref['bytes'] and hashlib.sha256(raw).hexdigest() == ref['sha256']
    return json.loads(raw)

if sys.argv[1:] == ['--self-check']:
    def sample(counts, bad=False, different=False):
        return [{'repeat': i + 1, 'status': 'unavailable' if bad and i == 2 else 'valid',
                 'reviews': [{'checkpoint_ids': ['changed' if different and i == 2 else 'initial']} for _ in range(n)]}
                for i, n in enumerate(counts)]
    tests = [
        (sample([0, 0, 0]), 'no_final_reviews', False),
        (sample([1, 1, 1]), 'three_reports_at_matching_checkpoints', True),
        (sample([1, 0, 1]), 'mixed_report_presence', False),
        (sample([1, 1, 1], bad=True), 'insufficient_valid_repetitions', False),
        (sample([1, 1, 1], different=True), 'different_review_checkpoint_sets', False),
    ]
    for rows, expected, eligible in tests:
        checked = availability(rows)
        assert checked['coverage'] == expected and checked['review_judgments_available_for_comparison'] is eligible
    result = {'status': 'passed', 'synthetic_analysis_checks': len(tests), 'model_calls': 0,
              'actual_evaluation_cases_added': 0, 'M1_complete': False}
    put('comparison-coverage-self-check-v01.json', result)
    print(json.dumps(result))
    raise SystemExit(0)

assert sys.argv[1:] == []
terminal_path = H / 'terminal-result-v01.json'
terminal = json.loads(terminal_path.read_text(encoding='utf-8'))
assert terminal['status'].startswith('closed_') and terminal['M1_complete'] is False
freeze = json.loads((H / 'routing-fixed156-v01/freeze.json').read_text(encoding='utf-8'))
driver_path = W / freeze['actual_directory'] / 'driver-summary.json'
driver = json.loads(driver_path.read_text(encoding='utf-8')) if driver_path.exists() else None
if driver:
    driver_ref = reference(driver_path)
    assert next(item for item in terminal['source_refs'] if item['path'] == driver_ref['path']) == driver_ref
report_ref = driver.get('report', {}).get('json') if driver and driver.get('report') else None
report = bound(report_ref) if report_ref else None
accepted = bool(report and (terminal.get('report_validation') or {}).get('status') == 'passed')
groups = []
fields = defaultdict(lambda: defaultdict(list))
members_by_group = defaultdict(list)
if accepted:
    for row in report['rows']:
        members_by_group[(row['case_id'], row['arm'])].append(row)
    for group in report['repeat_groups']:
        members = members_by_group[(group['case_id'], group['arm'])]
        covered = availability(members)
        groups.append({**group, **covered, 'original_judgment_preserved': True})
    for row in report['rows']:
        if row['status'] != 'valid':
            continue
        for turn in row['turns']:
            for item in turn.get('expectation_coverage', {}).get('explicit_field_comparisons', []):
                key = (row['case_id'], row['arm'], item['checkpoint_id'], item['key'])
                fields[key][row['repeat']].append({
                    'actual': item['actual'], 'expected': item['expected'], 'original_status': item['status'],
                    'output_ref': item['actual_output_ref'], 'expectation_source': item['expectation_source'],
                    'expectation_pointer': item['expectation_pointer']})

field_groups = []
for (case, arm, checkpoint, key), repetitions in sorted(fields.items()):
    valid_three = availability(members_by_group[(case, arm)])['three_valid_repetitions']
    present = sorted(repetitions)
    comparable = valid_three and present == [1, 2, 3]
    values = {str(rep): [v['actual'] for v in items] for rep, items in sorted(repetitions.items())}
    same = len({canonical(v) for v in values.values()}) == 1 if comparable else None
    field_groups.append({'case_id': case, 'arm': arm, 'checkpoint_id': checkpoint, 'key': key,
                         'observed_repetitions': present, 'three_valid_repetitions': valid_three,
                         'descriptively_comparable': comparable, 'actual_values_same': same,
                         'actual_values_by_repetition': values,
                         'observations': {str(rep): items for rep, items in sorted(repetitions.items())},
                         'difference_is_not_automatically_error': True})

eligible = [g for g in groups if g['review_judgments_available_for_comparison']]
summary = {
    'planned_repeat_groups': 52,
    'coverage_categories': dict(Counter(g['coverage'] for g in groups)),
    'raw_review_verdict_same_including_empty_lists': sum(g['review_verdict_same'] is True for g in groups),
    'raw_same_with_no_final_reviews': sum(g['coverage'] == 'no_final_reviews' and g['review_verdict_same'] is True for g in groups),
    'three_report_groups_at_matching_checkpoints': len(eligible),
    'eligible_raw_review_verdict_same': sum(g['review_verdict_same'] is True for g in eligible),
    'eligible_raw_review_verdict_different': sum(g['review_verdict_same'] is False for g in eligible),
    'declared_field_groups_observed': len(field_groups),
    'declared_field_groups_with_three_valid_observations': sum(g['descriptively_comparable'] for g in field_groups),
    'declared_field_values_same': sum(g['actual_values_same'] is True for g in field_groups),
    'declared_field_values_different': sum(g['actual_values_same'] is False for g in field_groups),
    'declared_field_values_not_comparable': sum(g['actual_values_same'] is None for g in field_groups),
}
limits = [
    'Original repeat and variant fingerprints cover final terminal state and N05 structural projections, not every F01 field or natural-language meaning.',
    'Original review judgment fingerprints include N05 verdict statuses and selected M07 target, check and future-comparison fields; empty review lists also have an equal fingerprint.',
    'Availability categories qualify the original values without changing the original report, expectations, pass conditions or source outputs.',
    'Declared-field comparisons cover only fields already present in the frozen checker expectations. They are descriptive, not new acceptance criteria.',
    'Different question counts or other values require source review; equality does not prove accuracy. Repeated observations and their provenance remain visible.',
]
result = {'schema_version': 'M1-COMPARISON-COVERAGE-SUPPLEMENT-0.1',
          'status': 'descriptive_supplement' if accepted else 'unavailable_without_accepted_final_report',
          'terminal_source': reference(terminal_path), 'report_source': report_ref,
          'analysis_source': reference(Path(__file__)), 'source_report_accepted': accepted,
          'summary': summary if accepted else None, 'repeat_groups': groups, 'declared_field_groups': field_groups,
          'limits': limits, 'new_model_calls': 0, 'originals_modified': False,
          'original_trial_regraded': False, 'new_acceptance_threshold': False,
          'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False, 'M1_complete': False}
put('comparison-supplement-v01.json', result)

def esc(value):
    return str(value).replace('|', '\\|').replace('\n', ' ')

lines = ['# 비교 범위와 반복 자료의 가용성', '',
         '[원 결과](RESULT.md) · [상세 값·근거](comparison-supplement-v01.json)', '',
         '원 실행·판정·기대표는 변경하지 않았다. 다음 표는 원 집계의 적용 범위를 설명하는 추가 읽기 결과다. 모델 재평가와 사용자 의미 승인을 수행하지 않는다.', '']
if not accepted:
    lines += ['최종 보고서가 검사에서 채택되지 않아 비교 보충 집계를 수행하지 않았다. 이를 일치0·오류0으로 해석하지 않는다.', '']
else:
    lines += ['| 항목 | 관측 |', '|---|---|']
    labels = [
        ('원 집계의 판정 목록 일치(빈 목록 포함)', 'raw_review_verdict_same_including_empty_lists'),
        ('그중 세 번 모두 최종 보고서가 없는 묶음', 'raw_same_with_no_final_reviews'),
        ('세 번 모두 같은 체크포인트에 보고서가 있는 묶음', 'three_report_groups_at_matching_checkpoints'),
        ('위 묶음의 원 판정 목록 일치 / 불일치', None),
        ('명시 필드의 세 번 유효 관측이 있는 묶음', 'declared_field_groups_with_three_valid_observations'),
        ('명시 필드 값 일치 / 차이 / 대조 불가', None),
    ]
    for label, key in labels:
        value = summary[key] if key else (
            str(summary['eligible_raw_review_verdict_same']) + ' / ' + str(summary['eligible_raw_review_verdict_different'])
            if label.startswith('위 묶음') else
            str(summary['declared_field_values_same']) + ' / ' + str(summary['declared_field_values_different']) + ' / ' + str(summary['declared_field_values_not_comparable']))
        lines.append('| ' + label + ' | ' + str(value) + ' |')
    lines += ['', '보고서가 없는 보류·범위 밖 종결은 정상 관측일 수 있지만, 빈 판정 목록의 일치를 실제 검토 판정의 반복 검증으로 해석하지 않는다. 구조 비교에는 F01의 모든 핵심 조건과 자연어 내용이 들어 있지 않다.', '',
              '세 번 대조 가능한 명시 필드 중 값이 달랐던 항목:', '',
              '| 자료 | 방식 | 체크포인트 | 필드 | 반복별 원 값 |', '|---|---|---|---|---|']
    differences = [g for g in field_groups if g['actual_values_same'] is False]
    for g in differences:
        lines.append('| ' + ' | '.join(esc(v) for v in [g['case_id'], g['arm'], g['checkpoint_id'], g['key'], canonical(g['actual_values_by_repetition'])]) + ' |')
    if not differences:
        lines.append('| 이 조건에서 확인한 차이 없음 | — | — | — | 미실행·대조 불가까지 일치했다고 뜻하지 않음 |')
    lines += ['', '질문 수 등의 차이를 자동 오류로 바꾸지 않는다. 원 기준이 허용한 차이인지 원문·실제 출력과 대조해야 한다. 명시 필드가 없는 내용, 자연어 의미와 M1 최종 정확성은 이 보충 집계가 대신하지 않는다.', '']
lines += ['R3-B 미확정·사용자 최종 확인 미실행·기존 승인 범위를 유지한다. M1 미완료.', '']
with (H / 'comparison-supplement-v01.md').open('x', encoding='utf-8', newline='\n') as stream:
    stream.write('\n'.join(lines))
print(json.dumps({'status': result['status'], 'summary': result['summary'], 'new_model_calls': 0}, ensure_ascii=False))
