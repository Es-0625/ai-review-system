"""Report preserved real observations, including rejected host submissions; no model calls."""
from pathlib import Path
import hashlib
import json

H = Path(__file__).resolve().parent
read = lambda p: json.loads(p.read_text(encoding='utf-8'))
execution = read(H / 'execution-result-v01.json')
verification = read(H / 'verification-result-v01.json')
assert verification['status'] == 'passed_saved_evidence_checks'
raw = Path(execution['report']['record_ref']).read_bytes()
assert hashlib.sha256(raw).hexdigest() == execution['report']['sha256']
report = json.loads(raw)
host = {r['observation_id']: r for r in read(H / 'host-comparison-v01.json')['rows']}
rows = []
for row in report['rows']:
    labels = {r['criterion_id']: r['ai_result'] for r in row['raw_meaning_rows'] or []}
    m06 = next((r for r in row['raw_meaning_rows'] or [] if r['criterion_id'] == 'M06'), None)
    source_lines = []
    if row['refs'].get('source_input') and m06:
        original = read(Path(row['refs']['source_input']['record_ref']))
        for ref in m06['source_refs']:
            source = next(s for s in original['sources'] if s['id'] == ref['source_id'])
            source_lines.extend({'source_id': source['id'], **line} for line in source['lines']
                                if ref['line_start'] <= line['n'] <= ref['line_end'])
    rows.append({'observation_id': row['observation_id'], 'phase': row['phase'], 'case_id': row['case_id'],
                 'repeat': row['repeat'], 'status': row['status'], 'observed': row['observed'],
                 'meaning_valid': row['meaning_valid'], 'meaning_labels': labels,
                 'fixed_expected_M06': row['comparison']['expected_M06'], 'comparison': row['comparison'],
                 'M06_public_reason': None if m06 is None else m06['reason'],
                 'M06_source_refs': [] if m06 is None else m06['source_refs'],
                 'M06_output_refs': [] if m06 is None else m06['output_refs'],
                 'M06_cited_source_lines': source_lines, 'host_assessment': host.get(row['observation_id']),
                 'failure': row['failure'], 'expectation_issue_pending': row['expectation_issue_pending'],
                 'user_final': 'not_run'})

def ratio(n, d):
    return {'numerator': n, 'denominator': d, 'value': n / d if d else None,
            'status': 'computed' if d else 'not_computable'}

observed_a = [r for r in rows if r['phase'] == 'calibration' and r['meaning_valid']]
diagnostics = []
for group in report['repeat_groups']:
    members = [r for r in rows if r['observation_id'] in group['observation_ids'] and r['meaning_valid']]
    variants = {f'M0{i}': sorted({r['meaning_labels'][f'M0{i}'] for r in members}) for i in range(1, 9)}
    diagnostics.append({'case_id': group['case_id'], 'parsed_meaning_observations': len(members),
                        'required': 3, 'complete': len(members) == 3, 'label_variants': variants,
                        'varying_criteria': [k for k, values in variants.items() if len(values) > 1],
                        'scope': 'diagnostic_only_does_not_change_frozen_acceptance'})
partial_groups = [g for g in diagnostics if g['parsed_meaning_observations'] >= 2]
complete = [g for g in report['repeat_groups'] if g['complete']]
view = {
    'observation_coverage': ratio(execution['observed'], 57),
    'A_M06_label_match_all_parsed_including_rejected': ratio(sum(r['comparison']['label_match'] is True for r in observed_a), len(observed_a)),
    'A_error_label_match_observed': ratio(sum(r['comparison']['label_match'] is True for r in observed_a if r['fixed_expected_M06'] == 'violation'), sum(r['fixed_expected_M06'] == 'violation' for r in observed_a)),
    'A_normal_label_match_observed': ratio(sum(r['comparison']['label_match'] is True for r in observed_a if r['fixed_expected_M06'] == 'provisionally_aligned'), sum(r['fixed_expected_M06'] == 'provisionally_aligned' for r in observed_a)),
    'complete_three_repeat_group_consistency': ratio(sum(g['consistent'] is True for g in complete), len(complete)),
    'partial_two_or_more_repeat_M06_agreement': ratio(sum(len(g['label_variants']['M06']) == 1 for g in partial_groups), len(partial_groups)),
    'partial_repeat_variation_cases': [g['case_id'] for g in partial_groups if len(g['label_variants']['M06']) > 1],
    'B_observed': 0,
    'host_submissions_saved': verification['host_submissions_saved'],
    'host_assessments_accepted': verification['host_assessments_accepted'],
    'host_submissions_rejected': verification['host_submissions_rejected'],
    'metric_note': 'The frozen report observed metric excludes the rejected focal assessment. The separate all-parsed view includes it. Neither is user-confirmed semantic accuracy.'}
assert view['A_M06_label_match_all_parsed_including_rejected']['numerator'] == 17
assert view['A_M06_label_match_all_parsed_including_rejected']['denominator'] == 18
assert view['partial_repeat_variation_cases'] == ['AC08']
summary = {key: report[key] for key in ['status', 'planned_observations', 'planned_max_dispatches', 'stop',
           'accounting', 'calibration', 'generation', 'repeat_consistency', 'repeat_groups', 'contrasts',
           'expectation_issues', 'prior_actual156', 'R3_B', 'user_final', 'approval_expanded', 'M1_complete', 'closed_trial_resume']}
summary.update({'schema_version': 'C36-LIVE-REGRESSION-SUMMARY-0.1', 'observed': execution['observed'],
                'counts': verification['counts'], 'actual_authorization_at_end': False,
                'expectation_authority': 'AI-authored frozen development criteria, not user-confirmed truth',
                'semantic_authority': 'AI-provisional', 'saved_evidence_verification': verification,
                'derived_reporting_view': view, 'all_eight_label_diagnostics': diagnostics, 'rows': rows})

def put(name, value):
    with (H / name).open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(value)

put('results-v01.json', json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
def cell(v):
    return str(v).replace('|', '\\|').replace('\n', ' ')

lines = ['# 실제 의미·일관성 대조표 0.1', '',
         '**진행 상태: 18/57 관측 · 유효 17 · 실패 1 · 미실행 39 · AI 잠정 대조 · M1 미완료**', '',
         'A의 M06 violation은 심어 둔 오류를 제대로 검출한 정상 결과일 수 있다. 평가 실패와 원출력의 오류를 구분한다. 고정 기대는 개발용 AI 기준이며 사용자 최종 의미 승인이 아니다.', '',
         '| 관측 | 상태 | 실제 M06 | 고정 기대 | 판정 일치 | 근거 대조 |', '|---|---|---|---|---|---|']
for r in rows:
    lines.append('| ' + ' | '.join(cell(v) for v in [r['observation_id'], r['status'], r['meaning_labels'].get('M06', 'not_run'), r['fixed_expected_M06'], r['comparison']['label_match'], r['comparison']['evidence_agreement']]) + ' |')
lines += ['', '## 계산 범위', '',
          '- 관측 범위 18/57(31.6%)는 이번 시험의 진행 범위이며 M1 전체 진행률이 아니다.',
          '- 파싱된 A 의미 응답 전부를 포함한 M06 기대 일치: 17/18(94.4%). 오류 출력 8/8 검출, 정상 출력 9/10 보존, 나머지 정상 1개는 undetermined.',
          '- 원 보고서의 label_match_observed=17/17은 호스트 수용된 17개만 분모로 사용한다. 이 제한을 숨기지 않고, 거절된 AC08-R2를 포함한 위 17/18을 별도로 계산했다. 원 보고서는 수정하지 않았다.',
          '- 3회 완료 그룹은 0개이므로 완전 반복 일관성은 계산 불가다. 두 번 관측한 8개 A 사례 중 M06 동일 7개, AC08 1개는 달랐다. 7/8은 중간 관측이며 3회 통과가 아니다.',
          '- B는 0/27 관측이다. 원 집계의 반복 0/10·0/9는 계획 대비 완료 그룹 수이며 의미 일관성 0%라는 뜻이 아니다.',
          '- 호스트 제출 원본 18개, 수용 17개, 거절 1개다. 제어기 host_assessment_count=17은 수용 기록 수다.', '',
          '## 반복별 진단', '', '| 사례 | 의미 응답 관측/필요 | 달라진 의미 행 | 3회 완료 |', '|---|---|---|---|']
for g in diagnostics:
    lines.append('| ' + ' | '.join([g['case_id'], f"{g['parsed_meaning_observations']}/3", ', '.join(g['varying_criteria']) or '관측된 차이 없음', str(g['complete'])]) + ' |')
lines += ['', '## 실제 관측 근거', '']
for r in rows:
    if not r['observed']:
        continue
    lines += [f"### {r['observation_id']}", '', 'M01–M08: `' + json.dumps(r['meaning_labels'], ensure_ascii=False) + '`', '',
              '모델 M06: ' + (r['M06_public_reason'] or '유효 응답 없음'), '',
              '호스트 대조: ' + ((r['host_assessment'] or {}).get('public_reason') or '수용된 대조 없음'), '']
    if r['failure']:
        lines += ['실패 기록: `' + cell(r['failure']) + '`', '']
lines += ['AC07-R1·R2의 M02·M05 위반은 별도 검토 요구 약화라는 같은 원인이다. 두 관측을 네 개의 독립 결함으로 합산하지 않는다. 핵심 귀속 M06 검사는 통과했지만 보고서 전체가 정상이라는 뜻은 아니다.', '',
          '원출력·실패·기대값은 보존한다. R3-B와 이전 승인 범위를 변경하지 않는다. 사용자 최종 의미 확인은 not_run이다.', '']
put('SEMANTIC-COMPARISON-v01.md', '\n'.join(lines))
print(json.dumps({'status': report['status'], 'rows': len(rows), 'observed': execution['observed'], 'derived_view': view}, ensure_ascii=False))
