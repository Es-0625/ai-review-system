"""Summarize immutable actual records after completion; no model or gold input authoring."""
from pathlib import Path
import hashlib
import json

directory = Path(__file__).resolve().parent
read = lambda path: json.loads(Path(path).read_text(encoding='utf-8'))
execution = read(directory / 'execution-result-v01.json')
verified = read(directory / 'verification-result-v01.json')
assert verified['status'] == 'passed_saved_evidence_checks'
report_bytes = Path(execution['report']['record_ref']).read_bytes()
assert hashlib.sha256(report_bytes).hexdigest() == execution['report']['sha256']
report = json.loads(report_bytes)
host_by_id = {row['observation_id']: row for row in read(directory / 'host-comparison-v01.json')['rows']}

def ratio(numerator, denominator):
    return {'numerator': numerator, 'denominator': denominator,
            'value': numerator / denominator if denominator else None,
            'status': 'computed' if denominator else 'not_computable'}

def formatted(value):
    if value['denominator'] == 0:
        return '계산 불가(분모 0)'
    return f"{value['numerator']}/{value['denominator']} ({value['value']:.1%})"

rows = []
for row in report['rows']:
    meaning = row['raw_meaning_rows'] or []
    labels = {item['criterion_id']: item['ai_result'] for item in meaning}
    focal = next((item for item in meaning if item['criterion_id'] == 'M06'), None)
    host = host_by_id.get(row['observation_id'])
    rows.append({
        'observation_id': row['observation_id'], 'phase': row['phase'], 'case_id': row['case_id'],
        'repeat': row['repeat'], 'status': row['status'], 'observed': row['observed'],
        'meaning_valid': row['meaning_valid'], 'meaning_labels': labels,
        'fixed_expected_M06': row['comparison']['expected_M06'], 'comparison': row['comparison'],
        'M06_public_reason': focal['reason'] if focal else None,
        'M06_source_refs': focal['source_refs'] if focal else [],
        'M06_output_refs': focal['output_refs'] if focal else [],
        'host_assessment': host,
        'host_disagreements': [item['criterion_id'] for item in (host or {}).get('meaning_rows', [])
                               if item['status'] == 'disagreement'],
        'host_undetermined': [item['criterion_id'] for item in (host or {}).get('meaning_rows', [])
                             if item['status'] == 'undetermined'],
        'failure': row['failure'], 'expectation_issue_pending': row['expectation_issue_pending'],
        'refs': row['refs'], 'user_final': 'not_run'})
assert len(rows) == 57
assert sum(row['observed'] for row in rows) == execution['observed']

diagnostics = []
for group in report['repeat_groups']:
    members = [row for row in rows if row['observation_id'] in group['observation_ids'] and row['meaning_valid']]
    variants = {f'M0{i}': sorted({row['meaning_labels'][f'M0{i}'] for row in members}) for i in range(1, 9)}
    diagnostics.append({'case_id': group['case_id'], 'parsed_meaning_observations': len(members),
                        'required': 3, 'complete': len(members) == 3, 'label_variants': variants,
                        'varying_criteria': [key for key, values in variants.items() if len(values) > 1],
                        'scope': 'diagnostic_only_does_not_change_frozen_acceptance'})

parsed_a = [row for row in rows if row['phase'] == 'calibration' and row['meaning_valid']]
error_a = [row for row in parsed_a if row['fixed_expected_M06'] == 'violation']
normal_a = [row for row in parsed_a if row['fixed_expected_M06'] == 'provisionally_aligned']
complete_groups = [group for group in report['repeat_groups'] if group['complete']]
partial_groups = [group for group in diagnostics if group['parsed_meaning_observations'] >= 2]
view = {
    'observation_coverage': ratio(execution['observed'], 57),
    'A_observation_coverage': ratio(sum(row['observed'] for row in rows if row['phase'] == 'calibration'), 30),
    'B_observation_coverage': ratio(sum(row['observed'] for row in rows if row['phase'] == 'generation'), 27),
    'A_M06_label_match_all_parsed_including_rejected': ratio(sum(row['comparison']['label_match'] is True for row in parsed_a), len(parsed_a)),
    'A_error_label_match_all_parsed': ratio(sum(row['comparison']['label_match'] is True for row in error_a), len(error_a)),
    'A_normal_label_match_all_parsed': ratio(sum(row['comparison']['label_match'] is True for row in normal_a), len(normal_a)),
    'complete_three_repeat_group_consistency': ratio(sum(group['consistent'] is True for group in complete_groups), len(complete_groups)),
    'partial_two_or_more_repeat_M06_agreement': ratio(sum(len(group['label_variants']['M06']) == 1 for group in partial_groups), len(partial_groups)),
    'host_submissions_saved': verified['host_submissions_saved'],
    'host_assessments_accepted': verified['host_assessments_accepted'],
    'host_submissions_rejected': verified['host_submissions_rejected'],
    'host_disagreement_observations': [row['observation_id'] for row in rows if row['host_disagreements']],
    'metric_note': 'All-parsed A label comparison includes rejected host submissions. Host acceptance, model labels, fixed expectations and user confirmation remain separate. Zero complete groups means not computable, not zero-percent consistency.'}
summary = {key: report[key] for key in ['status', 'planned_observations', 'planned_max_dispatches', 'stop',
           'accounting', 'calibration', 'generation', 'repeat_consistency', 'repeat_groups', 'contrasts',
           'expectation_issues', 'prior_actual156', 'R3_B', 'user_final', 'approval_expanded', 'M1_complete', 'closed_trial_resume']}
summary.update({'schema_version': 'C39-LIVE-REGRESSION-SUMMARY-0.1', 'observed': execution['observed'],
                'counts': verified['counts'], 'actual_authorization_at_end': False,
                'expectation_authority': 'Frozen AI-authored development criteria, not user-confirmed truth',
                'semantic_authority': 'AI-provisional', 'saved_evidence_verification': verified,
                'derived_reporting_view': view, 'all_eight_label_diagnostics': diagnostics, 'rows': rows})

def save(name, value):
    with (directory / name).open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(value)

def cell(value):
    return str(value).replace('|', '\\|').replace('\n', ' ')

counts = verified['counts']
lines = ['# 실제 의미·일관성 대조표 0.1', '',
         f"**진행 상태: {execution['observed']}/57 관측 · 유효 {counts['valid']} · 실패 {counts['failed']} · 검사 불가 {counts['unavailable']} · 미실행 {counts['not_run']} · M1 미완료**", '',
         '모든 의미 대조는 AI 잠정 판단이다. A는 고정 출력의 오류 검출 시험이므로 M06 violation이 올바른 검출일 수 있다. A의 다른 의미 행은 진단 기록이며, A 통과를 출력 전체 품질 통과로 확대하지 않는다.', '',
         '| 관측 | 관측 상태 | 실제 M06 | 고정 기대 | 판정 일치 | 근거 대조 | 호스트 불일치 |',
         '|---|---|---|---|---|---|---|']
for row in rows:
    values = [row['observation_id'], row['status'], row['meaning_labels'].get('M06', 'not_run'),
              row['fixed_expected_M06'], row['comparison']['label_match'], row['comparison']['evidence_agreement'],
              ('불일치: ' + (', '.join(row['host_disagreements']) or '없음') +
               '; 판단 불가: ' + (', '.join(row['host_undetermined']) or '없음'))
              if row['host_assessment'] else '미관측']
    lines.append('| ' + ' | '.join(cell(value) for value in values) + ' |')
lines += ['', '## 분모와 계산 범위', '',
          '- 전체 관측 범위: ' + formatted(view['observation_coverage']) + '. M1 전체 진행률이 아니다.',
          '- A 관측: ' + formatted(view['A_observation_coverage']) + '; B 관측: ' + formatted(view['B_observation_coverage']) + '.',
          '- 거절 제출을 포함한 파싱된 A 전체 M06 기대 일치: ' + formatted(view['A_M06_label_match_all_parsed_including_rejected']) + '.',
          '- 오류 고정 출력의 기대 일치: ' + formatted(view['A_error_label_match_all_parsed']) + '; 정상 고정 출력: ' + formatted(view['A_normal_label_match_all_parsed']) + '.',
          '- 3회 완료 그룹의 고정 핵심 판정 일관성: ' + formatted(view['complete_three_repeat_group_consistency']) + '.',
          '- 2회 이상 관측한 그룹의 M06 동일성: ' + formatted(view['partial_two_or_more_repeat_M06_agreement']) + '. 이 값으로 미완료 3회 반복을 통과 처리하지 않는다.',
          f"- 호스트 제출 {verified['host_submissions_saved']}개, 수용 {verified['host_assessments_accepted']}개, 거절 {verified['host_submissions_rejected']}개다.",
          '- 원 보고서의 수용 관측 기준 지표와 위의 파싱 응답 전체 지표를 구분한다. 미실행·검사 불가를 정상으로 채우지 않는다.', '',
          '## 반복 진단', '', '| 사례 | 의미 응답 수/필요 | 달라진 의미 행 | 세 번 관측 |', '|---|---|---|---|']
for group in diagnostics:
    lines.append('| ' + ' | '.join([group['case_id'], f"{group['parsed_meaning_observations']}/3",
                                  ', '.join(group['varying_criteria']) or '관측된 차이 없음', str(group['complete'])]) + ' |')
lines += ['', '## 원문에 연결한 대조 기록', '']
for row in rows:
    if not row['observed']:
        continue
    lines += [f"### {row['observation_id']}", '',
              'M01–M08: `' + json.dumps(row['meaning_labels'], ensure_ascii=False) + '`', '',
              '모델 M06: ' + (row['M06_public_reason'] or '유효 응답 없음'), '',
              '호스트: ' + ((row['host_assessment'] or {}).get('public_reason') or '제출된 대조 없음'), '']
    for host_row in (row['host_assessment'] or {}).get('meaning_rows', []):
        if host_row['status'] != 'supported':
            lines += [host_row['criterion_id'] + ' ' + host_row['status'] + ': ' + host_row['public_reason'], '']
    if row['failure']:
        lines += ['실패 기록: `' + cell(row['failure']) + '`', '']
lines += ['같은 원인의 여러 M행을 독립 오류로 합산하지 않는다. 고유 출력 수와 원인별 결함 수의 해석은 결과 보고서에 별도로 남긴다.', '',
          '사용자의 5개 한정 의미 확인과 1개 일반 기준 선택은 [승인 범위 기록](USER-CONFIRMATIONS-v01.md)에 별도로 보존했다. 새 반복·다른 필드·전체 보고서·R3-B·M1의 승인으로 확대하지 않는다.', '']
save('results-v01.json', json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
save('SEMANTIC-COMPARISON-v01.md', '\n'.join(lines))
print(json.dumps({'status': report['status'], 'observed': execution['observed'], 'counts': counts,
                  'derived_reporting_view': view}, ensure_ascii=False))
