"""Derive a public comparison from preserved final artifacts, without repairing outputs."""
from pathlib import Path
import hashlib, json
H = Path(__file__).resolve().parent
read = lambda p: json.loads(p.read_text(encoding='utf-8'))
execution = read(H / 'execution-result-v01.json')
verification = read(H / 'verification-result-v01.json')
assert verification['status'] == 'passed_saved_evidence_checks'
report_ref = execution['report']
raw = Path(report_ref['record_ref']).read_bytes()
assert hashlib.sha256(raw).hexdigest() == report_ref['sha256']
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
    rows.append({'observation_id': row['observation_id'], 'phase': row['phase'], 'repeat': row['repeat'],
                 'status': row['status'], 'observed': row['observed'], 'meaning_valid': row['meaning_valid'],
                 'meaning_labels': labels, 'fixed_expected_M06': row['comparison']['expected_M06'],
                 'comparison': row['comparison'], 'M06_public_reason': None if m06 is None else m06['reason'],
                 'M06_source_refs': [] if m06 is None else m06['source_refs'],
                 'M06_output_refs': [] if m06 is None else m06['output_refs'],
                 'M06_cited_source_lines': source_lines,
                 'host_assessment': host.get(row['observation_id']),
                 'failure': row['failure'], 'expectation_issue_pending': row['expectation_issue_pending'],
                 'user_final': 'not_run'})
summary = {key: report[key] for key in ['status', 'planned_observations', 'planned_max_dispatches', 'stop',
           'accounting', 'calibration', 'generation', 'repeat_consistency', 'repeat_groups', 'contrasts',
           'expectation_issues', 'prior_actual156', 'R3_B', 'user_final', 'approval_expanded', 'M1_complete', 'closed_trial_resume']}
summary.update({'schema_version': 'C33-LIVE-REGRESSION-SUMMARY-0.1', 'observed': execution['observed'],
                'counts': verification['counts'], 'actual_authorization_at_end': False,
                'expectation_authority': 'AI-authored frozen development criteria, not user-confirmed truth',
                'semantic_authority': 'AI-provisional', 'saved_evidence_verification': verification,
                'rows': rows})
diagnostics = []
for group in report['repeat_groups']:
    members = [r for r in rows if r['observation_id'] in group['observation_ids'] and r['meaning_valid']]
    variants = {f'M0{i}': sorted({r['meaning_labels'][f'M0{i}'] for r in members}) for i in range(1, 9)}
    diagnostics.append({'case_id': group['case_id'], 'observed_valid_meaning': len(members),
                        'required': 3, 'complete': len(members) == 3, 'label_variants': variants,
                        'varying_criteria': [k for k, values in variants.items() if len(values) > 1],
                        'scope': 'diagnostic_all_eight_labels_not_a_replacement_for_frozen_acceptance'})
summary['all_eight_label_diagnostics'] = diagnostics
def put(name, text):
    with (H / name).open('x', encoding='utf-8', newline='\n') as f:
        f.write(text)
put('results-v01.json', json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
def cell(value):
    return str(value).replace('|', '\\|').replace('\n', ' ')
lines = ['# 실제 의미·일관성 대조표 0.1', '',
         f"**관측 {execution['observed']}/57 · 유효 {verification['counts']['valid']} · 상태 {report['status']} · 사용자 최종 확인 별도**", '',
         'A의 M06 위반 탐지는 미리 만든 오류 출력에 대한 올바른 판정일 수 있다. 원출력의 오류와 평가의 실패를 구분한다. 고정 기대는 개발용 AI 기준이며 사용자 최종 정답이 아니다. 미실행은 실패나 정확한 결과로 집계하지 않는다.', '',
         '| 관측 | 상태 | 실제 M06 | 고정 기대 | 판정 일치 | 근거 대조 |',
         '|---|---|---|---|---|---|']
for row in rows:
    values = [row['observation_id'], row['status'], row['meaning_labels'].get('M06', 'not_run'),
              row['fixed_expected_M06'], row['comparison']['label_match'], row['comparison']['evidence_agreement']]
    lines.append('| ' + ' | '.join(cell(v) for v in values) + ' |')
lines.extend(['', '## 실제 관측의 공개 근거', ''])
for row in rows:
    if not row['observed']:
        continue
    lines.extend([f"### {row['observation_id']}", '',
                  f"M01–M08: `{json.dumps(row['meaning_labels'], ensure_ascii=False)}`", '',
                  '실제 M06 이유: ' + (row['M06_public_reason'] or '유효한 의미 응답 없음'), '',
                  '호스트 대조: ' + ((row['host_assessment'] or {}).get('public_reason') or '확정된 호스트 대조 없음'), ''])
    if row['failure']:
        lines.extend(['실행·판정 차단 기록: `' + cell(row['failure']) + '`', ''])
lines.extend(['## 반복 일관성', '', '| 사례 | 관측/필요 | 3회 완료 | 의미 지문 일치 | 정확성 대조 모두 충족 |', '|---|---|---|---|---|'])
for group in report['repeat_groups']:
    values = [group['case_id'], f"{group['observed']}/{group['required']}", group['complete'], group['consistent'], group['all_accurate']]
    lines.append('| ' + ' | '.join(cell(v) for v in values) + ' |')
lines.extend(['', 'null은 계산 불가 또는 미확인을 뜻한다. 3회가 모두 관측되고 의미 지문이 확정된 그룹만 일관성을 계산한다. A의 고정 핵심 판정은 M06과 근거 대조이며, 다른 7행은 진단용이다. B는 8행과 속성·준비 조건을 함께 검사한다. R3-B·기존 의미 승인·M1 완료로 확대하지 않는다.', '',
              '## 8개 기준의 추가 진단', '', '| 사례 | 유효 의미 관측/필요 | 판정이 달라진 기준 |', '|---|---|---|'])
for group in diagnostics:
    lines.append('| ' + ' | '.join([group['case_id'], f"{group['observed_valid_meaning']}/3", ', '.join(group['varying_criteria']) or '관측된 차이 없음']) + ' |')
lines.extend(['', '3회 미완료 그룹의 차이 없음은 일관성 통과가 아니다. 실제 판정별 값은 요약 JSON에 보존한다. 이 추가 진단으로 고정 수용 기준을 바꾸거나 미실행을 채우지 않는다.', ''])
put('SEMANTIC-COMPARISON-v01.md', '\n'.join(lines))
print(json.dumps({'status': report['status'], 'observed': execution['observed'], 'rows': len(rows),
                  'counts': verification['counts'], 'repeat_groups': len(report['repeat_groups'])}))
