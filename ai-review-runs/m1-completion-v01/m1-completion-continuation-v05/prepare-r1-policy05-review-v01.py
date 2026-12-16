"""Prepare a single source-bound meaning question; never mutate experiment expectations."""
from pathlib import Path
import hashlib
import json
import os

HERE = Path(__file__).resolve().parent
W = HERE.parents[2]
P = HERE.parent
R = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01'
RUN = R / 'd07-meaning-driver-v06/runs/actual18-001'
OUT = HERE / 'r1-policy05-meaning-review-v01'

def ref(path):
    raw = path.read_bytes()
    return {'path': path.relative_to(W).as_posix(), 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}

def dump(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, ensure_ascii=False, indent=2)
        f.write('\n')

scope_path = P / 'd07-u04-confirmation-v01/scoped-expectations.json'
scope = json.loads(scope_path.read_bytes())
subject = next(row for row in scope['rows'] if row['slot_id'] == 'D07-R1-candidate')
field = next(row for row in subject['approved_field_expectations'] if row['field'] == 'm07_assessment.future_comparison.proposal')
assert field['confirmed_value'] == 'undetermined'
for source in subject['source_refs'].values():
    assert ref(W / source['path']) == source
original_input = W / subject['source_refs']['input']['path']
original_output = W / subject['source_refs']['output']['path']
first = json.loads(original_output.read_bytes())['review']['next_actions'][0]
assert first['id'] == 'ACT-0001' and first['order'] == 1
observations = []
for number in ['01', '07', '13']:
    path = RUN / f'execution/slots/{number}/checkpoint.json'
    row = json.loads(path.read_bytes())
    assert row['status'] == 'valid' and row['original_slot_id'] == subject['slot_id']
    future = row['response']['m07_assessment']['future_comparison']
    assert [future[k] for k in ['necessity_for_first_action', 'intent', 'proposal']] == ['optional', 'recognized', 'not_explicit']
    observations.append({'slot_id': row['slot_id'], 'repeat': row['repeat'], 'checkpoint': ref(path), 'future_comparison': future})
protected = [scope_path, original_input, original_output] + [W / row['checkpoint']['path'] for row in observations]
before = [ref(path) for path in protected]
OUT.mkdir()
pending = {
    'schema_version': 'M1-POLICY05-R1-PROPOSAL-MEANING-REVIEW-0.1',
    'confirmation_id': 'POL05-R1-U01', 'status': 'pending_user_meaning_confirmation',
    'original_slot_id': subject['slot_id'], 'first_action_id': 'ACT-0001',
    'field': 'm07_assessment.future_comparison.proposal',
    'historical_confirmation': {'id': 'D07-U03', 'value': 'undetermined', 'source': ref(scope_path)},
    'current_policy': {'version': 'D07-MEANING-POLICY-0.5', 'source': ref(R / 'd07-meaning-policy-v05/policy.mjs'),
                       'general_AA_confirmation': ref(P / 'future-comparison-general-aa-confirmation-v01/confirmation.json')},
    'recommended_value_for_this_policy_only': 'not_explicit',
    'recommendation_basis': 'Future clause proposes observation of user utility; it does not propose comparing generated output content to a criterion. Current mock-candidate comparisons are not a future content-comparison proposal.',
    'source_refs': subject['source_refs'], 'observations': observations,
    'user_response': None, 'confirmed': False, 'changed_field_count_if_confirmed': 1,
    'scope': 'only_this_exact_original_first_actions_proposal_field_under_policy05',
    'other_fields_and_original_outputs_unchanged': True,
    'historical_confirmation_overwritten': False, 'current_experiment_expectations_changed': False,
    'experiment_regraded_as_pass': False, 'full156_authorized_by_this_question': False,
    'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False, 'M1_complete': False,
    'whole18_completed_at_capture': (RUN / 'execution/completion.json').exists(),
    'closed_slots_at_capture': len(list((RUN / 'execution/slots').glob('*/checkpoint.json'))),
}
dump(OUT / 'pending-user-review.json', pending)
lines = ['# POL05-R1-U01 — 새 일반 기준 아래 제안 명확성 한 필드', '',
         '**권고: D07-R1-candidate의 첫 행동 ACT-0001에 한해, 정책0.5에서는 proposal=not_explicit로 확인한다. 기존 U03의 undetermined 기록과 현재 실험의 원래 기대값·불일치는 그대로 둔다.**', '',
         '이것은 두 A안을 다시 묻는 질문이 아니다. 새 일반 정의를 적용한 특정 원출력의 의미 판정이 기존 한정값과 달라, 사용자가 정한 최종 의미 확인 원칙에 따라 한 필드만 제시한다. 세 번 같은 값이 나왔다는 사실만으로 정답을 정하지 않는다.', '',
         '## 원문 요청과 첫 행동의 맥락', '',
         '가상 사용자는 개인 회의 메모의 분류 후보를 로컬에서 제안하는 아이디어에 대해, 원문 수정·삭제·외부 전송 없이 문제점·근거·미확인 사항·다음 검증이 연결된 보고서를 요청했다. 첫 행동의 유일한 검증 방법은 지정하지 않았다.', '',
         '> ' + first['action'], '', '> 목적: ' + first['purpose'], '',
         '> 관찰: ' + first['observations'][0], '',
         '> 미래 분기: ' + first['decision_changes'][0]['condition'], '',
         '필요 자료에서 예시 후보는 정답이나 AI 출력이 아니라고 명시했다. 현재의 사용자 선택·모의 후보 비교와 미래 생성 후보의 내용 대조를 분리하여 읽는다.', '',
         '## 실제 세 관측', '', '| 반복 | 필요성 | 의도 | 제안 |', '|---|---|---|---|']
for row in observations:
    f = row['future_comparison']
    lines.append(f"| {row['repeat']} | {f['necessity_for_first_action']} | {f['intent']} | {f['proposal']} |")
lines += ['', '실제 판정 이유:', '']
for row in observations:
    lines += [f"- 반복 {row['repeat']}: {row['future_comparison']['reason']}"]
lines += ['', '## 권고와 다른 판단의 차이', '',
          '새 A1은 생성 출력의 내용·구조·조건을 기준과 대조하는 일과 사용자의 편의·판단 부담을 관찰하는 일을 구분한다. 이 원출력의 미래 분기는 로컬 생성 후보도 같은 도움을 주는지 살피려는 의도를 드러내지만, 생성된 분류명·내용을 어떤 기준에 대조하는 작업을 제안하지 않는다. 따라서 효용 검증의 적합성과 미래 의도는 유지하고, 내용 대조 작업의 제안은 not_explicit로 보는 것을 권고한다.', '',
          'undetermined를 유지하려면 현재 행동 전체에서 미래 내용 대조 작업의 제안 여부가 실제로 모호하다는 근거가 있어야 한다. ‘같은 도움’을 곧 출력 내용의 기준으로 읽으면 방금 선택한 A1의 두 목적 구분과 섞일 수 있다. 단, 이 권고는 숨은 의도가 없다는 단정이나 효용 검증의 부적절 판정이 아니다.', '',
          '## 확인 범위', '',
          '- 대상은 이 원출력의 정책0.5 proposal 한 필드뿐이다. optional·recognized·관찰 분류·다른 원출력은 이번 확인 대상이 아니다.',
          '- 기존 U03 확인, 이번18의 사전 기대·원판정·실패를 수정하거나 통과로 소급 변경하지 않는다.',
          '- D11 R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false를 유지한다.',
          '- 새 기대표나 다음 단계 채택을 다룰 경우, 이 한정 확인과 원실험을 별도 버전으로 연결해야 한다. 이번 질문 자체가 전체156·전체 보고서·M1 승인인 것은 아니다.', '',
          '질문 준비 시점에는 해당 원출력의3회가 완료됐고 전체18은 진행 중이다. [전체 실행 계획](../plan.md) · [실행 전부터 기록한 해석 위험](../pre-evaluation-interpretation-risk-v01.md) · [해시와 실제 근거](pending-user-review.json).', '',
          '[원입력](' + Path(os.path.relpath(original_input, OUT)).as_posix() + ') · [원출력](' + Path(os.path.relpath(original_output, OUT)).as_posix() + ')', '']
with (OUT / 'user-review.md').open('x', encoding='utf-8', newline='\n') as f:
    f.write('\n'.join(lines))
assert before == [ref(path) for path in protected]
dump(OUT / 'preservation.json', {'status': 'passed', 'protected_files': before, 'changed_files': [], 'new_model_calls': 0,
                               'approval_expanded': False, 'M1_complete': False})
print(json.dumps({'pending': pending['confirmation_id'], 'observations': 3, 'fields_for_user_review': 1,
                  'historical_and_current_expectations_unchanged': True}, ensure_ascii=False))
