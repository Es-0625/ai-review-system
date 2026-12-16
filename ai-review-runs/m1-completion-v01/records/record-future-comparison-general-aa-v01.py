"""Record two explicit general-policy choices without regrading any old observation."""
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
W = HERE.parents[2]
P = HERE.parent
OLD = P / 'm1-completion-continuation-v04'
DEST = P / 'future-comparison-general-aa-confirmation-v01'
LIMITS = dict(user_final='not_run', approval_expanded=False, R3_B='undetermined', M1_complete=False)

def ref(path):
    raw = path.read_bytes()
    return dict(path=path.relative_to(W).as_posix(), sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw))

def write(name, value):
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2) + '\n'
    with (DEST / name).open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(text)

old_paths = [OLD / name for name in [
    'future-comparison-scope-decision-v01.md', 'future-comparison-scope-pending-v01.json',
    'future-proposal-explicitness-decision-v01.md', 'future-proposal-explicitness-pending-v01.json',
    'pending-general-policy-review-v01.md', 'meaning18-analysis-v01/evidence.json',
    'meaning18-adoption-blocked-v01.json', 'result-v01.md']]
old_paths += [P / 'd07-user-confirmation-v01/confirmation.json',
              P / 'd07-u04-confirmation-v01/confirmation.json',
              P / 'd07-u04-confirmation-v01/scoped-expectations.json']
scope = json.loads(old_paths[-1].read_bytes())
assert scope['unique_approved_field_positions'] == 9
assert ref(old_paths[-1])['sha256'] == '0622bc4036fe296c042429eb346637970e02760d4ef240036c73babb369313f9'
for row in scope['rows']:
    for source in row['source_refs'].values():
        path = W / source['path']
        assert ref(path) == source
        old_paths.append(path)
old_paths = list(dict.fromkeys(old_paths))
before = [ref(path) for path in old_paths]
DEST.mkdir()
choices = [
    dict(decision_id='FUTURE-SCOPE-A-01', choice='A',
         exact_user_response='A안: 출력과 기준의 대조, 사용자 효용 관찰을 구분 (권고)',
         decision_document=ref(OLD / 'future-comparison-scope-decision-v01.md'),
         approved_definition='명확한 미래 출력 대조는 실제 생성 출력의 내용·구조·정한 조건을 기준에 직접 대조하는 제안이다. 사용자 효용 관찰은 별도 검증 목적이며 유효한 첫 행동일 수 있다. 정성적 내용 기준·조건부 제안·지시어는 배제하지 않는다.'),
    dict(decision_id='FUTURE-PROPOSAL-A-01', choice='A',
         exact_user_response='A안: 대조 작업 자체의 제안이 확인돼야 명확하다고 판단 (권고)',
         decision_document=ref(OLD / 'future-proposal-explicitness-decision-v01.md'),
         approved_definition='기준의 장래 용도·사용 의도와 대조 작업 자체의 제안을 구분한다. 결과와 기준을 대조하는 작업이 제안됐는지 확인되지 않으면 명확성은 미확정으로 남긴다. 특정 표현·파일명·수치·완성된 실행 절차를 필수로 추가하지 않는다.')]
write('captured-user-message.md', '# 일반 기준 A·A 사용자 응답\n\n현재 대화에서 사용자는 각각의 결정안을 인용하여 아래와 같이 답했다.\n\n' + '\n\n'.join('> ' + row['exact_user_response'] for row in choices) + '\n\n두 일반 기준만 확인한 것이며 기존 특정 출력·R3-B·M1 전체를 새로 승인한 것이 아니다.\n')
write('confirmation.json', dict(schema_version='M1-FUTURE-COMPARISON-GENERAL-AA-CONFIRMATION-0.1',
    status='two_general_policy_choices_confirmed', source_kind='current_conversation_explicit_user_message',
    choices=choices, confirmed_choice_count=2, general_policy_confirmation=True,
    scope='the_two_named_general_definitions_for_new_versions_only',
    captured_user_message=ref(DEST / 'captured-user-message.md'), captured_user_message_public=False,
    prior_pending_records_preserved=True, historical_judgments_changed=False,
    prior_expectations_changed=False, new_observations_user_confirmed=False,
    basis_classification_user_confirmed=False, whole_M07_confirmed=False,
    whole_report_confirmed=False, actual_new_model_calls=0, **LIMITS))
assert before == [ref(path) for path in old_paths]
write('preservation.json', dict(status='passed', files=before, changed_files=[], actual_new_model_calls=0, **LIMITS))
write('README.md', '# 미래 비교 일반 기준 A·A 확인\n\n**두 일반 기준은 각각 A로 확정했다. 과거 실험·원판정·한정 확인의 범위는 바꾸지 않는다.**\n\n1. 출력의 내용·구조·조건과 기준의 직접 대조를 사용자 효용 관찰과 구분한다.\n2. 미래 기준의 용도·활용 의도와 대조 작업 자체의 명확한 제안을 구분한다.\n\n효용 검증은 유효한 첫 행동일 수 있다. 정성적 내용 기준·조건부 제안·지시어를 금지하거나 특별한 동사·파일명·수치·완성된 절차를 필수로 요구하지 않는다. 관련성·현재 필수성·미래 의도·제안 명확성·현재 실행 여부를 계속 분리한다.\n\n이번 확인은 새로운 일반 정의 두 개에 한정된다. 기존 U03·U04의 특정 원출력 확인, 현재·과거 평가의 기대값과 실패, requirement.basis의 미확인 분류를 소급 승인하지 않는다. 전체 user_final not_run, approval_expanded false, D11 R3-B undetermined, M1_complete false를 유지한다.\n\n[구조화 확인 기록](confirmation.json) · [이전 기록 보존 검사](preservation.json) · [다음 적용·검증 계획](../m1-completion-continuation-v05/plan.md).\n')
print(json.dumps(dict(status='recorded', confirmed_choices=2, preserved_files=len(before),
                     historical_expectations_unchanged=True, **LIMITS), ensure_ascii=False))
