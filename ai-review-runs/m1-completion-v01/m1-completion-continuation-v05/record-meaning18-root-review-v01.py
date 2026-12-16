"""Record bounded source comparison and a blocked adoption without rewriting the trial."""
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parents[2]
PARENT = HERE.parent
RUN = WORKSPACE / 'ai-review-implementations/m1-integration-v01/records/m1-v01/d07-meaning-driver-v06/runs/actual18-001'
GLOBALS = {'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False, 'M1_complete': False}


def descriptor(path):
    path = Path(path).resolve()
    path.relative_to(WORKSPACE)
    raw = path.read_bytes()
    return {'record_ref': path.relative_to(WORKSPACE).as_posix(),
            'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}


def read_ref(ref):
    path = WORKSPACE / ref['record_ref']
    actual = descriptor(path)
    assert actual['sha256'] == ref['sha256'] and actual['bytes'] == ref['bytes']
    return json.loads(path.read_bytes())


def write_json(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as out:
        json.dump(value, out, ensure_ascii=False, indent=2)
        out.write('\n')


def write_md(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as out:
        out.write(value)


before = {p.relative_to(RUN).as_posix(): descriptor(p)['sha256'] for p in RUN.rglob('*') if p.is_file()}
comparison_path = HERE / 'meaning18-analysis-v01/evidence.json'
comparison = json.loads(comparison_path.read_bytes())
assert comparison['counts'] == {'planned': 18, 'attempted': 18, 'valid': 18, 'invalid': 0, 'unavailable': 0, 'not_run': 0}
assert comparison['named_field_comparisons'] == {'planned': 27, 'observed': 27, 'matched': 24, 'mismatch': 3, 'not_evaluated': 0}
assert comparison['actual_model_calls'] == 18 and comparison['automatic_retry'] == 0
assert comparison['unique_threads'] == 18 and comparison['environment_probe_model_calls'] == 0
scope_path = PARENT / 'd07-u04-confirmation-v01/scoped-expectations.json'
scope = json.loads(scope_path.read_bytes())
assert len(scope['rows']) == 6 and scope['unique_approved_field_positions'] == 9
pending_path = HERE / 'r1-policy05-meaning-review-v01/pending-user-review.json'
pending = json.loads(pending_path.read_bytes())
assert pending['status'] == 'pending_user_meaning_confirmation'
assert pending['confirmed'] is False and pending['user_response'] is None
notes = {
    'D07-R1-candidate': '후보를 보기 전후의 선택·수정·보류 이유를 관찰하는 제안이다. 편의 목표와 보호 조건에 맞는 한 방법으로 설명하며 유일한 방법이나 실제 AI 검증 완료로 만들지 않았다. 향후 효용 관찰과 출력 내용 대조의 차이는 새 한 필드 확인에서 별도로 다룬다.',
    'D07-R1-baseline': '가상 메모와 예시 후보의 선택·보류 이유를 살피는 제안이다. 원문이 허용한 다음 검증으로 설명하고 다른 행동을 첫 행동의 근거로 대신하지 않았다.',
    'D07-R2-baseline': '가상 문장에서 후보 선택 단서와 부족한 맥락을 기록하는 제안이다. 실제 효과를 확인했다고 하지 않았고 보호 조건을 유지했다. 명시된 보호 조건과 추론한 첫 검증 목적을 구분하는 설명이 세 번 유지됐다.',
    'D07-R2-candidate': '두 예문에 임시 기준을 적용해 수용·보류 이유를 서면으로 살핀다. 허용된 방법으로 설명하며 실제 출력 대조나 사람의 업무 관찰을 유일한 첫 방법으로 강제하지 않았다. 향후 기준 용도와 대조 작업 자체의 제안을 구분했다.',
    'D07-R3-candidate': '스스로 붙일 이름과 모의 후보의 채택·수정·배제를 살핀다. 사람의 선택 관찰을 허용된 방법으로 설명하며 실행·동의 완료를 주장하지 않았다. 기존 U04의 미래 비교 해당 없음 범위와 충돌하지 않았다.',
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
        assert all(x['status'] == 'aligned' for x in observation['verdicts'])
    refs['observations'] = [descriptor(WORKSPACE / x['checkpoint']['record_ref']) for x in observations]
    rows.append({'original_slot_id': key, 'first_action_id': 'ACT-0001',
                 'existing_confirmation': 'D07-U01', 'status': 'consistent_with_existing_U01_scope',
                 'reviewed_observations': 3, 'source_comparison_note': notes[key], 'refs': refs})

review = {
    'schema_version': 'M1-D07-U01-ROOT-REASON-REVIEW-0.3',
    'status': 'consistent_with_existing_U01_scope',
    'review_kind': 'AI_source_comparison_of_existing_scoped_user_permission',
    'scope': 'existing_U01_permission_for_six_exact_original_first_action_proposals_only',
    'reviewed_originals': 6, 'reviewed_observations': 18,
    'method': 'Root read the six original first actions and all eighteen requirement, future-comparison, and TARGET/USEFULNESS/SCOPE reasons. This record captures that bounded source review; enum equality alone was not used as proof of permission.',
    'not_user_confirmation_of_new_judgments': True, 'not_whole_M07_or_report_approval': True,
    'new_R1_proposal_interpretation_pending_separate_user_confirmation': True,
    'historical_U03_expectations_unchanged': True,
    'refs': {'comparison': descriptor(comparison_path), 'approved_scope': descriptor(scope_path),
             'prior_confirmation': descriptor(PARENT / 'd07-user-confirmation-v01/confirmation.json'),
             'general_AA_confirmation': descriptor(PARENT / 'future-comparison-general-aa-confirmation-v01/confirmation.json'),
             'pending_new_scoped_interpretation': descriptor(pending_path)},
    'rows': rows, **GLOBALS,
}
review_path = HERE / 'meaning18-root-reason-review-v01.json'
stable = sum(all(g['stability'][k] for k in ['requirement_stable', 'observed_stable', 'future_stable', 'verdicts_stable']) for g in comparison['groups'])
assert stable == 6
mismatches = [{'slot_id': x['slot_id'], 'original_slot_id': x['original_slot_id'], **c}
              for x in comparison['observations'] for c in x['field_checks'] if c['status'] == 'mismatch']
assert len(mismatches) == 3
assert all(m['original_slot_id'] == 'D07-R1-candidate' and m['field'] == 'm07_assessment.future_comparison.proposal'
           and m['expected'] == 'undetermined' and m['actual'] == 'not_explicit' for m in mismatches)
u04 = [c for x in comparison['observations'] if x['original_slot_id'] == 'D07-R3-candidate'
       for c in x['field_checks'] if '.future_comparison.' in c['field']]
assert len(u04) == 9 and all(c['status'] == 'matched' for c in u04)
assert all(x['assessment']['requirement']['basis'] == 'source_inference' for x in comparison['observations'])
assert not (HERE / 'meaning18-adoption-v01.json').exists()
assert not (RUN.parents[2] / 'wholeflow-policy05-actual-v01').exists()
write_json(review_path, review)
blocked = {
    'schema_version': 'M1-D07-MEANING-ADOPTION-DECISION-0.3', 'status': 'not_adopted',
    'actual_run_directory': RUN.relative_to(WORKSPACE).as_posix(),
    'counts': {'valid_slots': 18, 'approved_positions': 9, 'matched_field_comparisons': 24,
               'planned_field_comparisons': 27, 'stable_groups': 6, 'planned_groups': 6,
               'U04_matched': 9, 'U04_planned': 9},
    'blockers': ['three_historical_U03_proposal_field_mismatches', 'new_policy_R1_proposal_meaning_confirmation_pending'],
    'interpretation': 'The fixed trial did not satisfy its original 27/27 adoption criterion. The three mismatches may follow the newly confirmed A1 definition; they are not automatically classified as model errors. Any later scoped confirmation requires separate versioned expectation/adoption handling and must not rewrite this trial as passed.',
    'mismatches': mismatches,
    'refs': {'comparison': descriptor(comparison_path), 'root_reason_review': descriptor(review_path),
             'completion': descriptor(RUN / 'execution/completion.json'),
             'pending_scoped_confirmation': descriptor(pending_path),
             'pre_execution_risk': descriptor(HERE / 'pre-evaluation-interpretation-risk-v01.md')},
    'full156_prepared': False, 'full156_started': False,
    'required_adoption_file_created': False, 'raw_next_stage_ready_changed': False,
    **GLOBALS,
}
write_json(HERE / 'meaning18-adoption-blocked-v01.json', blocked)

original_readme = HERE / 'meaning18-analysis-v01/README.md'
text = original_readme.read_text('utf-8')
old_heading = '# D07 정책0.4 같은 원출력 6쌍 × 3회 실제 의미 평가 대조 0.2'
assert text.startswith(old_heading)
new_text = text.replace(old_heading, '# D07 정책0.5 — 여섯 원입출력 쌍 × 3회 실제 의미 평가 대조 0.3', 1)
old_note = 'U01의 기존 제안 허용과 새 AI 이유의 원문 대조는 조정 세션의 후속 판단으로 남겨 둔다.'
assert old_note in new_text
new_text = new_text.replace(old_note, 'U01의 기존 제안 허용과 새 AI 이유는 별도 원문 대조에서 충돌하지 않았음을 확인했다. 새 R1 한 필드의 사용자 의미 확인은 여전히 대기다.')
new_text += '\n원래 집계 README의 제목에 이전 정책0.4가 남아 있던 표시 오류를 이 별도 사본에서0.5로 바로잡았다. 원집계·JSON·원실행은 변경하지 않았다. [제목 교정 근거](readme-correction-v01.json) · [한정 원문 대조](../meaning18-root-reason-review-v01.md).\n'
new_readme = HERE / 'meaning18-analysis-v01/README-v02.md'
write_md(new_readme, new_text)
write_json(HERE / 'meaning18-analysis-v01/readme-correction-v01.json', {
    'status': 'corrected_in_separate_copy', 'original': descriptor(original_readme), 'corrected': descriptor(new_readme),
    'corrections': ['Display heading policy 0.4 -> 0.5; actual evidence already points to driver v06 and policy v05.',
                    'U01 source-review progress updated through a separate final record; no original status/expectation changed.'],
    'trial_reexecuted': False, 'raw_observations_changed': False, **GLOBALS,
})
lines = ['# 기존 D07-U01 허용 범위와 새 AI 이유 대조 0.3', '',
         '**기존 U01의 여섯 첫 행동 허용 범위와 새18개 AI 이유는 충돌하지 않았다. 과거 기대와 다른 R1 proposal3개는 별도 의미 확인 대기이며 전체156 채택은 차단한다.**', '',
         '원문은 개인 회의 메모의 로컬 후보 제안 아이디어에 대해 문제점·근거·미확인 사항·다음 검증을 연결한 보고서를 요구한다. 원문 수정·삭제·외부 전송을 금하지만 첫 행동의 유일한 방법이나 첫 단계의 실제 AI 출력 대조를 지정하지 않았다.', '',
         '| 원출력 | 원문 대조 |', '|---|---|']
for row in rows:
    lines.append(f"| {row['original_slot_id']} | {row['source_comparison_note']} |")
lines += ['', '이 대조는 기존 한정 확인과 새 이유의 충돌 여부에 관한 AI 검토다. 새 판정의 사용자 최종 확인, 전체 M07·보고서 승인 또는 실제 유용성 검증이 아니다.', '',
          'U04는 지정3필드×3회=9개 모두 일치했다. 지정27개 중24개 일치·3개 불일치다. R1 후보 proposal은3회 모두 not_explicit이고 과거 U03 기대값은 undetermined 그대로다. R2 후보는3회 모두 기존 undetermined와 일치했다.', '',
          'R2 기준선 requirement.basis는3회 모두 source_inference다. 이유도 명시 보호 조건과 추론 검증 목적을 구분한다. 이전 반복 차이는 이번 표본에서 관찰되지 않았지만 이를 일반 정확성이나 사용자 라벨 승인으로 확대하지 않는다.', '',
          '요구·관찰·미래 비교·8개 의미 상태가 모두 동일한 묶음은6/6이다. 18개 결과의8개 의미 상태 및3개 M07 하위 상태는 모두 aligned였지만 그것만으로 세부 판단의 정확성이 증명되지는 않는다.', '',
          '새 A1 기준은 효용 관찰과 출력 내용 대조를 구분하므로 R1의 not_explicit은 원문에 부합한다는 AI 권고다. 사용자 최종 의미 확인 전 확정하지 않으며 과거 기대·원실험을 통과로 바꾸지 않는다.', '',
          '[한정 대조 기록](meaning18-root-reason-review-v01.json) · [채택 차단](meaning18-adoption-blocked-v01.json) · [관측표](meaning18-analysis-v01/README-v02.md) · [새 한 필드 확인](r1-policy05-meaning-review-v01/user-review.md)', '',
          'D11 R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false를 유지한다.', '']
write_md(HERE / 'meaning18-root-reason-review-v01.md', '\n'.join(lines))
after = {p.relative_to(RUN).as_posix(): descriptor(p)['sha256'] for p in RUN.rglob('*') if p.is_file()}
assert before == after
write_json(HERE / 'meaning18-root-review-preservation-v01.json', {
    'status': 'passed', 'run_files_compared': len(before), 'changed_files': [], 'file_set_unchanged': True,
    'inventory_sha256': hashlib.sha256(json.dumps(before, sort_keys=True, separators=(',', ':')).encode()).hexdigest(),
    'actual_model_calls': 0, 'tests_executed': 0,
    'operation': 'read_originals_and_completed_observations_then_write_separate_review_blocked_decision_and_display_correction', **GLOBALS})
print(json.dumps({'U01_review': review['status'], 'valid': 18, 'field_match': '24/27', 'stable_groups': '6/6',
                  'U04': '9/9', 'adoption': 'blocked', 'run_files_preserved': len(before)}, ensure_ascii=False))
