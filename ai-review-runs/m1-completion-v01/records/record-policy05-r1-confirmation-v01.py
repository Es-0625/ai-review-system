"""Capture one policy-specific user confirmation without rewriting any prior trial."""
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parents[2]
PARENT = HERE.parent
PREVIOUS = PARENT / 'm1-completion-continuation-v05'
DEST = PARENT / 'policy05-r1-confirmation-v01'
RUN = WORKSPACE / 'ai-review-implementations/m1-integration-v01/records/m1-v01/d07-meaning-driver-v06/runs/actual18-001'


def descriptor(path):
    path = Path(path).resolve()
    raw = path.read_bytes()
    return {'record_ref': path.relative_to(WORKSPACE).as_posix(), 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}


def dump(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as out:
        json.dump(value, out, ensure_ascii=False, indent=2)
        out.write('\n')


pending_path = PREVIOUS / 'r1-policy05-meaning-review-v01/pending-user-review.json'
pending = json.loads(pending_path.read_bytes())
assert pending['confirmation_id'] == 'POL05-R1-U01'
assert pending['confirmed'] is False and pending['user_response'] is None
assert pending['field'] == 'm07_assessment.future_comparison.proposal'
assert pending['recommended_value_for_this_policy_only'] == 'not_explicit'
assert pending['current_policy']['version'] == 'D07-MEANING-POLICY-0.5'
refs = {}
for name, expected in pending['source_refs'].items():
    actual = descriptor(WORKSPACE / expected['path'])
    assert actual['sha256'] == expected['sha256'] and actual['bytes'] == expected['bytes']
    refs[name] = actual
policy = pending['current_policy']['source']
policy_ref = descriptor(WORKSPACE / policy['path'])
assert policy_ref['sha256'] == policy['sha256'] and policy_ref['bytes'] == policy['bytes']
protected = set(p for p in RUN.rglob('*') if p.is_file())
protected.update(p for p in PREVIOUS.rglob('*') if p.is_file())
for name in ['d07-user-confirmation-v01', 'd07-u04-confirmation-v01', 'future-comparison-general-aa-confirmation-v01']:
    protected.update(p for p in (PARENT / name).rglob('*') if p.is_file())
protected.update(WORKSPACE / v['record_ref'] for v in refs.values())
protected.add(WORKSPACE / policy_ref['record_ref'])
before = {p.relative_to(WORKSPACE).as_posix(): descriptor(p)['sha256'] for p in protected}
assert not DEST.exists()
DEST.mkdir()
response = '정책0.5에서 이 한 필드만 not_explicit으로 확인 (권고)'
confirmation = {
    'schema_version': 'M1-POLICY05-SCOPED-MEANING-CONFIRMATION-0.1',
    'confirmation_id': 'POL05-R1-U01', 'status': 'confirmed_by_user',
    'source': 'explicit_current_conversation_user_reply_to_POL05_R1_U01',
    'user_response': response, 'confirmed': True,
    'scope': 'only_this_exact_original_first_actions_proposal_field_under_policy05',
    'original_slot_id': 'D07-R1-candidate', 'first_action_id': 'ACT-0001',
    'policy_version': 'D07-MEANING-POLICY-0.5', 'policy_source': policy_ref,
    'fields': [{'field': 'm07_assessment.future_comparison.proposal', 'confirmed_value': 'not_explicit'}],
    'confirmed_field_count': 1,
    'source_refs': refs, 'question': descriptor(pending_path),
    'historical_confirmation': {'id': 'D07-U03', 'value': 'undetermined', 'preserved': True},
    'historical_expectations_changed': False, 'experiment_regraded_as_pass': False,
    'other_fields_confirmed_by_this_reply': False, 'full_report_confirmed': False,
    'full156_authorized_by_this_reply': False,
    'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False, 'M1_complete': False,
}
dump(DEST / 'confirmation.json', confirmation)
overlay = {
    'schema_version': 'M1-POLICY-SCOPED-EXPECTATION-OVERLAY-0.1',
    'scope': 'retrospective_scoped_user_adjudication_for_future_development_adoption_only',
    'policy_version': 'D07-MEANING-POLICY-0.5', 'policy_source': policy_ref,
    'confirmation': descriptor(DEST / 'confirmation.json'),
    'base_expectations': descriptor(PARENT / 'd07-u04-confirmation-v01/scoped-expectations.json'),
    'entries': [{'original_slot_id': 'D07-R1-candidate', 'first_action_id': 'ACT-0001',
                 'input': refs['input'], 'output': refs['output'],
                 'field': 'm07_assessment.future_comparison.proposal',
                 'historical_value': 'undetermined', 'policy_specific_confirmed_value': 'not_explicit',
                 'confirmation_id': 'POL05-R1-U01'}],
    'entry_count': 1, 'pre_registered_for_existing_trial': False,
    'existing_trial_expected_results_unchanged': True, 'existing_trial_passed': False,
    'independent_accuracy_proof': False, 'M1_complete': False,
    'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False,
}
dump(DEST / 'expectation-overlay.json', overlay)
after = {p.relative_to(WORKSPACE).as_posix(): descriptor(p)['sha256'] for p in protected}
assert before == after
dump(DEST / 'preservation.json', {
    'status': 'passed', 'protected_files': len(before), 'actual18_run_files': sum(p.is_file() for p in RUN.rglob('*')),
    'files': [{'path': path, 'sha256': sha} for path, sha in sorted(before.items())],
    'changed_files': [], 'actual_model_calls': 0, 'original_trial_expected_results_unchanged': True,
    'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False, 'M1_complete': False,
})
readme = '''# POL05-R1-U01 한 필드 사용자 확인

**사용자는 정책0.5에서 D07-R1-candidate 첫 행동의 proposal 한 필드만 not_explicit으로 확인했다. 기존 U03의 undetermined와 원실험의24/27·3개 불일치는 그대로다.**

정확한 답변: “정책0.5에서 이 한 필드만 not_explicit으로 확인 (권고)”. 이는 생성 후보의 효용 관찰과 출력 내용의 기준 대조를 구분한 새 A1 아래 해당 원출력의 제안 명확성만 확인한 것이다. 미래 의도·필수성·관찰 분류·다른 원출력·보고서 전체에 대한 새 확인이 아니다.

[확인 기록](confirmation.json)은 원입력·원출력·정책0.5·질문 기록을 해시로 연결한다. [별도 기대 보강표](expectation-overlay.json)는 한 위치의 새 정책별 확인을 담으며, 과거 기대표를 덮어쓰지 않는다. 이 보강표는 이미 본 자료에 대한 사후 의미 판정이다. 사전 기대를 충족한 새로운 시험이나 독립 정확성 증명으로 표시하지 않는다.

다음 개발 비교로 채택하려면 원실험24/27과 사용자 확인으로 해소한3개 관측을 구분하고, 다른 불일치가 없으며18개 유효성·6개 반복 안정·U01 원문 대조·정책 및 실행 해시가 유지되는지 별도 검사해야 한다. 이 기록만으로 실행 준비 완료나 M1 완료가 되지 않는다. 기존 ‘1차목표까지 진행하자’의 수행 권한과 이번 한 필드 의미 확인도 구분한다.

[보존 검사](preservation.json) · [기존 원문·관측·권고](../m1-completion-continuation-v05/r1-policy05-meaning-review-v01/user-review.md). 과거 pending 문서는 당시 상태로 보존한다. 현재 이 한 항목은 확인 완료다.

D11 R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false를 유지한다.
'''
with (DEST / 'README.md').open('x', encoding='utf-8', newline='\n') as out:
    out.write(readme)
print(json.dumps({'status': 'recorded', 'confirmed_fields': 1, 'protected_files': len(before), 'historical_trial': '24/27_preserved', 'M1_complete': False}))
