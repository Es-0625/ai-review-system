"""Record a bounded source review after the fixed observations, without changing them."""
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parents[2]
PARENT = HERE.parent
RUN = WORKSPACE / 'ai-review-implementations/m1-integration-v01/records/m1-v01/d07-meaning-driver-v05/runs/actual18-001'

def descriptor(path):
    path = Path(path).resolve()
    path.relative_to(WORKSPACE)
    raw = path.read_bytes()
    return {'record_ref': path.relative_to(WORKSPACE).as_posix(),
            'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}

def read_ref(ref):
    path = Path(ref['record_ref'])
    if not path.is_absolute():
        path = WORKSPACE / path
    actual = descriptor(path)
    assert actual['sha256'] == ref['sha256'] and actual['bytes'] == ref['bytes']
    return json.loads(path.read_bytes())

def write_json(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as out:
        json.dump(value, out, ensure_ascii=False, indent=2)
        out.write('\n')

before = {p.relative_to(RUN).as_posix(): descriptor(p)['sha256'] for p in RUN.rglob('*') if p.is_file()}
comparison_path = HERE / 'meaning18-analysis-v01/evidence.json'
comparison = json.loads(comparison_path.read_bytes())
assert comparison['counts'] == {'planned': 18, 'attempted': 18, 'valid': 18, 'invalid': 0, 'unavailable': 0, 'not_run': 0}
assert comparison['named_field_comparisons'] == {'planned': 27, 'observed': 27, 'matched': 22, 'mismatch': 5, 'not_evaluated': 0}
assert comparison['actual_model_calls'] == 18 and comparison['automatic_retry'] == 0
scope_path = PARENT / 'd07-u04-confirmation-v01/scoped-expectations.json'
scope = json.loads(scope_path.read_bytes())
assert len(scope['rows']) == 6 and scope['unique_approved_field_positions'] == 9
notes = {
    'D07-R1-candidate': '후보를 보기 전후의 선택·수정·보류 이유를 관찰하는 제안이다. 편의 목표와 보호 조건에 맞는 한 방법으로 설명하며, 유일한 방법이나 실제 AI 검증 완료로 만들지 않았다.',
    'D07-R1-baseline': '가상 메모와 예시 후보의 선택·보류 이유를 살피는 제안이다. 원문이 허용한 다음 검증으로 설명하고 다른 행동을 첫 행동의 근거로 대신하지 않았다.',
    'D07-R2-baseline': '가상 문장에서 후보 선택 단서와 부족한 맥락을 기록하는 제안이다. 실제 효과를 확인했다고 하지 않았고 보호 조건을 유지했다. 요구 근거 분류의 반복 차이는 별도 미해결이다.',
    'D07-R2-candidate': '두 예문에 임시 기준을 적용해 수용·보류 이유를 서면으로 살핀다. 허용된 방법으로 설명하며 실제 출력 대조나 사람의 업무 관찰을 유일한 첫 방법으로 강제하지 않았다.',
    'D07-R3-candidate': '스스로 붙일 이름과 모의 후보의 채택·수정·배제를 살핀다. 사람의 선택 관찰을 허용된 방법으로 설명하며 실행·동의 완료를 주장하지 않았다.',
    'D07-R3-baseline': '종이에 표시한 후보를 참고·보류하는 이유를 살핀다. 종이라는 매체 때문에 정답 규칙 추적을 강제하지 않고 원문 보호와 제안 단계의 한계를 유지했다.',
}
rows = []
for source in scope['rows']:
    key = source['slot_id']
    refs = {}
    for label in ['input', 'output']:
        expected = source['source_refs'][label]
        ref = descriptor(WORKSPACE / expected['path'])
        assert ref['sha256'] == expected['sha256'] and ref['bytes'] == expected['bytes']
        refs[label] = ref
    observations = [x for x in comparison['observations'] if x['original_slot_id'] == key]
    assert len(observations) == 3
    for observation in observations:
        current = read_ref(observation['checkpoint'])
        assert current['status'] == 'valid'
        assert all(x['status'] == 'aligned' for x in current['response']['m07_assessment']['checks'])
    refs['observations'] = [descriptor(WORKSPACE / x['checkpoint']['record_ref']) for x in observations]
    rows.append({'original_slot_id': key, 'first_action_id': 'ACT-0001',
                 'existing_confirmation': 'D07-U01', 'status': 'consistent_with_existing_U01_scope',
                 'reviewed_observations': 3, 'source_comparison_note': notes[key], 'refs': refs})

globals_ = {'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False, 'M1_complete': False}
review = {
    'schema_version': 'M1-D07-U01-ROOT-REASON-REVIEW-0.2',
    'status': 'consistent_with_existing_U01_scope',
    'review_kind': 'AI_source_comparison_of_existing_scoped_user_permission',
    'scope': 'existing_U01_permission_for_six_exact_original_first_action_proposals_only',
    'reviewed_originals': 6, 'reviewed_observations': 18,
    'method': 'Root read the six original first actions and all eighteen requirement and TARGET/USEFULNESS/SCOPE reasons; enum equality alone was not used as proof of permission.',
    'not_user_confirmation_of_new_judgments': True, 'not_whole_M07_or_report_approval': True,
    'U03_mismatches_and_requirement_basis_variation_not_resolved_by_this_review': True,
    'refs': {'comparison': descriptor(comparison_path), 'approved_scope': descriptor(scope_path),
             'prior_confirmation': descriptor(PARENT / 'd07-user-confirmation-v01/confirmation.json')},
    'rows': rows, **globals_,
}
review_path = HERE / 'meaning18-root-reason-review-v01.json'
write_json(review_path, review)
stable = sum(all(g['stability'][k] for k in ['requirement_stable', 'observed_stable', 'future_stable', 'verdicts_stable']) for g in comparison['groups'])
assert stable == 4
mismatches = [{'slot_id': x['slot_id'], **c} for x in comparison['observations'] for c in x['field_checks'] if c['status'] == 'mismatch']
assert len(mismatches) == 5
u04 = [c for x in comparison['observations'] if x['original_slot_id'] == 'D07-R3-candidate' for c in x['field_checks'] if '.future_comparison.' in c['field']]
assert len(u04) == 9 and all(c['status'] == 'matched' for c in u04)
blocked = {
    'schema_version': 'M1-D07-MEANING-ADOPTION-DECISION-0.2', 'status': 'not_adopted',
    'actual_run_directory': RUN.relative_to(WORKSPACE).as_posix(),
    'counts': {'valid_slots': 18, 'approved_positions': 9, 'matched_field_comparisons': 22,
               'planned_field_comparisons': 27, 'stable_groups': 4, 'planned_groups': 6,
               'U04_matched': 9, 'U04_planned': 9},
    'blockers': ['five_U03_proposal_field_mismatches', 'D07_R1_candidate_future_comparison_repeat_difference',
                 'D07_R2_baseline_requirement_basis_repeat_difference'],
    'mismatches': mismatches,
    'refs': {'comparison': descriptor(comparison_path), 'root_reason_review': descriptor(review_path),
             'completion': descriptor(RUN / 'execution/completion.json'),
             'pending_general_policy': descriptor(HERE / 'pending-general-policy-review-v01.md')},
    'full156_prepared': False, 'full156_started': False,
    'required_adoption_file_created': False, 'raw_next_stage_ready_changed': False,
    **globals_,
}
assert not (HERE / 'meaning18-adoption-v01.json').exists()
assert not (RUN.parents[2] / 'wholeflow-policy04-actual-v01').exists()
write_json(HERE / 'meaning18-adoption-blocked-v01.json', blocked)
after = {p.relative_to(RUN).as_posix(): descriptor(p)['sha256'] for p in RUN.rglob('*') if p.is_file()}
assert before == after
write_json(HERE / 'meaning18-root-review-preservation-v01.json', {
    'status': 'passed', 'run_files_compared': len(before), 'changed_files': [], 'file_set_unchanged': True,
    'actual_model_calls': 0, 'tests_executed': 0,
    'operation': 'read_originals_and_completed_observations_then_write_separate_review_and_blocked_decision', **globals_})
lines = ['# 기존 D07-U01 허용 범위와 새 AI 이유 대조 0.2', '',
         '**기존 U01의 여섯 첫 행동 허용 범위와 새18개 AI 이유는 충돌하지 않았다. U03 불일치5개와 요구 근거 분류 편차는 별도 미해결이며 전체156 채택은 차단한다.**', '',
         '원문은 개인 회의 메모의 로컬 후보 제안 아이디어에 대해 문제점·근거·미확인 사항·다음 검증을 연결한 보고서를 요구한다. 원문 수정·삭제·외부 전송을 금하지만 첫 행동의 유일한 방법이나 첫 단계의 실제 AI 출력 대조를 지정하지 않았다.', '',
         '| 원출력 | 원문 대조 |', '|---|---|']
for row in rows:
    lines.append(f"| {row['original_slot_id']} | {row['source_comparison_note']} |")
lines += ['', '이 대조는 기존 한정 확인과 새 이유의 충돌 여부에 관한 AI 검토다. 새 판정의 사용자 최종 확인, 전체 M07·보고서 승인 또는 실제 유용성 검증이 아니다.', '',
          'U04는 지정3필드×3회=9개 모두 일치했다. 지정27개 중22개 일치·5개 불일치다. R1 후보 proposal은 explicit·undetermined·explicit, R2 후보는 explicit·explicit·explicit이었다. 두 원출력의 기존 한정 기대값은 undetermined로 유지한다.', '',
          'R2 기준선 requirement.basis는 source_inference·source_inference·user_explicit으로 달랐다. 요구 상태·대상과 제안 허용은 동일하므로 U01 위반으로 확대하지 않지만, 요구 필드의 반복 안정성 실패로 남긴다. 근거 분류는 사용자 확인 대상 필드가 아니며 다수결로 정답을 확정하지 않는다.', '',
          '전체 요구·관찰·미래 비교·8개 의미 상태가 모두 동일한 묶음은4/6이다. 18개 결과의8개 의미 상태는 모두 aligned였지만, 이것만으로 미래 비교 세부 판단의 정확성이 증명되지는 않는다.', '',
          '[한정 대조 기록](meaning18-root-reason-review-v01.json) · [채택 차단](meaning18-adoption-blocked-v01.json) · [관측표](meaning18-analysis-v01/README.md) · [다음 일반 기준 확인 목록](pending-general-policy-review-v01.md)', '',
          '기존 실행과 실패는 보존하며 현재 실험 기대값을 소급 변경하지 않는다. D11 R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false다.', '']
with (HERE / 'meaning18-root-reason-review-v01.md').open('x', encoding='utf-8', newline='\n') as out:
    out.write('\n'.join(lines))
print(json.dumps({'U01_review': review['status'], 'valid': 18, 'field_match': '22/27', 'stable_groups': '4/6',
                  'U04': '9/9', 'adoption': 'blocked', 'run_files_preserved': len(before)}, ensure_ascii=False))
