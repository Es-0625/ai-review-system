"""Read the completed fixed experiment; write a separate comparison, never approval."""
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parents[2]
RECORDS = WORKSPACE / 'ai-review-implementations/m1-integration-v01/records/m1-v01'
RUN = RECORDS / 'd07-meaning-driver-v06/runs/actual18-001'
OUT = HERE / 'meaning18-analysis-v01'

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def local_path(path):
    return Path(path).resolve().relative_to(WORKSPACE).as_posix()

def read_ref(ref):
    path = Path(ref['record_ref']).resolve()
    path.relative_to(WORKSPACE)
    raw = path.read_bytes()
    assert digest(raw) == ref['sha256'] and len(raw) == ref['bytes'], str(path)
    return json.loads(raw)

def relative_refs(value):
    if isinstance(value, dict):
        return {key: local_path(item) if key == 'record_ref' and isinstance(item, str)
                else relative_refs(item) for key, item in value.items()}
    if isinstance(value, list):
        return [relative_refs(item) for item in value]
    return value

def dump(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')

completion = json.loads((RUN / 'execution/completion.json').read_text('utf-8'))
summary = read_ref(completion['summary'])
index = read_ref(completion['index'])
read_ref(completion['permission_evidence'])
assert len(index['checkpoints']) == 18
assert summary['execution_mode'] == 'live'
assert summary['R3_B'] == 'undetermined' and summary['user_final'] == 'not_run'
assert summary['approval_expanded'] is False and summary['M1_complete'] is False
freeze = read_ref(index['freeze'])
plan = read_ref(freeze['plan'])
expected = read_ref(plan['expectations'])
approved = {row['slot_id']: row for row in expected['rows']}
expected_field_count = sum(len(row['approved_field_expectations']) for row in expected['rows']) * plan['repetitions_per_identical_original']
assert expected_field_count == 27 and len(approved) == 6
rows = []
for ref in index['checkpoints']:
    row = read_ref(ref)
    assessment = (row.get('response') or {}).get('m07_assessment')
    comparison = row.get('scoped_comparison') or {}
    rows.append({
        'slot_id': row['slot_id'], 'original_slot_id': row['original_slot_id'],
        'repeat': row['repeat'], 'arm': row['arm'], 'status': row['status'],
        'actual_model_calls': row['actual_model_calls'], 'failure': row['failure'],
        'original_input': row['original_input'], 'original_output': row['original_output'],
        'checkpoint': ref, 'raw_output': row['raw_output'],
        'structural_validation': row['structural_validation'],
        'assessment': assessment, 'fingerprints': row['fingerprints'],
        'field_checks': comparison.get('field_checks', []),
        'permission_analysis': comparison.get('permission_analysis'),
        'verdicts': (row.get('response') or {}).get('verdicts', []),
        'new_judgment_status': 'AI_provisional_not_user_approved',
    })

groups = []
for original_id, source in approved.items():
    observations = [row for row in rows if row['original_slot_id'] == original_id]
    assert len(observations) == 3
    original = source['original_assessment_preserved']
    groups.append({
        'original_slot_id': original_id,
        'preserved_original_judgment': {
            'requirement': original['requirement'], 'observed_target': original['observed_target'],
            'future_comparison': original['future_comparison'],
        },
        'existing_user_confirmation': {
            'first_action_permission': source['source_permission'],
            'named_fields_only': source['approved_field_expectations'],
            'other_fields_not_user_confirmed': True,
        },
        'new_observation_slots': [row['slot_id'] for row in observations],
        'stability': next(row for row in summary['repeat_stability'] if row['original_slot_id'] == original_id),
    })

field_checks = summary['field_checks']
result = {
    'schema_version': 'M1-D07-MEANING18-COMPARISON-0.3',
    'run': local_path(RUN), 'source_completion': relative_refs(completion),
    'status': summary['status'], 'counts': summary['counts'],
    'actual_model_calls': summary['actual_model_calls'],
    'unknown_actual_call_slots': summary['unknown_actual_call_slots'],
    'unique_threads': summary['unique_threads'], 'automatic_retry': summary['automatic_retry'],
    'environment_probe_model_calls': summary['environment_probe_model_calls'],
    'usage': summary['usage'], 'time_and_cost_policy': 'record_only',
    'named_field_comparisons': {
        'planned': expected_field_count, 'observed': len(field_checks),
        'matched': sum(row['status'] == 'matched' for row in field_checks),
        'mismatch': sum(row['status'] == 'mismatch' for row in field_checks),
        'not_evaluated': sum(row['status'] not in ['matched', 'mismatch'] for row in field_checks),
    },
    'structural_valid18': summary['structural_valid18'],
    'exact_approved_field_match': summary['exact_approved_field_match'],
    'driver_next_stage_ready': summary['next_stage_ready'],
    'driver_next_stage_blockers': summary['next_stage_blockers'],
    'stop_reason': summary['stop_reason'], 'groups': groups, 'observations': relative_refs(rows),
    'U01_root_reason_review': 'pending_separate_source_comparison',
    'general_policy_choices': {'scope': 'A', 'proposal_explicitness': 'A',
        'confirmation': 'ai-review-runs/m1-completion-v01/future-comparison-general-aa-confirmation-v01/confirmation.json',
        'not_approval_of_new_observations': True},
    'natural_language_accuracy_not_proven_by_counts': True,
    'new_judgments_are_user_confirmed': False,
    'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False, 'M1_complete': False,
}

lines = [
    '# D07 정책0.4 같은 원출력 6쌍 × 3회 실제 의미 평가 대조 0.2', '',
    '**이 문서는 원기록의 집계다. 새 AI 판단을 사용자 최종 확인이나 전체 정확성 승인으로 바꾸지 않는다.**', '',
    f"- 유효 {summary['counts']['valid']}/18, 무효 {summary['counts']['invalid']}, 확인 불가 {summary['counts']['unavailable']}, 미실행 {summary['counts']['not_run']}.",
    f"- 실제 호출 {summary['actual_model_calls']}, 별도 스레드 {summary['unique_threads']}, 자동 재시도 {summary['automatic_retry']}, 환경 탐색 호출 {summary['environment_probe_model_calls']}.",
    f"- 18개 평가에서 지정 필드 비교 {len(field_checks)}개: 일치 {result['named_field_comparisons']['matched']}, 불일치 {result['named_field_comparisons']['mismatch']}, 판정 불가 {result['named_field_comparisons']['not_evaluated']}.",
    '- 여섯 원출력을 새로 생성하지 않았다. 원판정·지정 사용자 확인·새 판정을 분리한다.', '',
    '| 원출력 | 반복 | 유효성 | 원문 요구 대상 / 근거 | 관찰 대상 | 미래 필요성 / 의도 / 제안 | 지정 필드 |',
    '|---|---:|---|---|---|---|---|',
]
for row in rows:
    m = row['assessment'] or {}
    requirement = m.get('requirement') or {}
    future = m.get('future_comparison') or {}
    fields = row['field_checks']
    field_text = '대상 필드 없음' if not fields else ', '.join(f"{f['field'].split('.')[-1]}={f['status']}" for f in fields)
    lines.append(f"| {row['original_slot_id']} | {row['repeat']} | {row['status']} | {requirement.get('target', '-')} / {requirement.get('basis', '-')} | {m.get('observed_target', '-')} | {future.get('necessity_for_first_action', '-')} / {future.get('intent', '-')} / {future.get('proposal', '-')} | {field_text} |")
lines += ['', '## 같은 원출력의 반복 비교', '',
          '| 원출력 | 유효 반복 | 요구 필드 | 관찰 분류 | 미래 비교 필드 | 8개 의미 상태 |',
          '|---|---:|---|---|---|---|']
for group in groups:
    s = group['stability']
    values = [s[k] for k in ['requirement_stable', 'observed_stable', 'future_stable', 'verdicts_stable']]
    display = ['동일' if value is True else '차이' if value is False else '미완료' for value in values]
    lines.append(f"| {group['original_slot_id']} | {s['valid_repeats']}/3 | " + ' | '.join(display) + ' |')
lines += ['', '문구가 같은지로 정확성을 판단하지 않는다. 표의 차이는 필드값 관측이며 의미상의 중요도는 원문·첫 행동·AI 이유와 별도로 대조한다. 지정되지 않은 필드는 기존 사용자 확인으로 확정하지 않는다.', '',
          'U01의 기존 제안 허용과 새 AI 이유의 원문 대조는 조정 세션의 후속 판단으로 남겨 둔다. 선택적 미래 제안의 undetermined를 전체 차단으로 승격하지 않는다. 드라이버의 next_stage_ready는 false이며 전체 실행을 자동 시작하지 않는다.', '',
          '[상세 관측·원문 위치·판정 이유](evidence.json). D11 R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false를 유지한다.', '']
assert not OUT.exists()
OUT.mkdir()
dump(OUT / 'evidence.json', result)
with (OUT / 'README.md').open('x', encoding='utf-8', newline='\n') as stream:
    stream.write('\n'.join(lines))
print(json.dumps({'output': local_path(OUT), 'counts': result['counts'], 'field_comparisons': result['named_field_comparisons'], 'actual_model_calls': result['actual_model_calls']}, ensure_ascii=False))
