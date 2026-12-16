"""Record explicit, source-bound D07 confirmations without changing original judgments.

No model, network, installation, or product-runtime mutation occurs here.
The captured user message is local-only. New generated records use exclusive writes.
"""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
REPORT = HERE.parent
WORKSPACE = REPORT.parents[1]
REVIEW = REPORT / 'd07-m07-review-v01'
POLICY = {'user_final': 'not_run', 'approval_expanded': False,
          'R3_B': 'undetermined', 'M1_complete': False}
OUTPUT_NAMES = ['confirmation.json', 'scoped-expectations.json',
                'meaning-repeat-subjects.json', 'preservation-manifest.json',
                'verification.json', 'README.md', 'next-plan.md']
assert all(not (HERE / n).exists() for n in OUTPUT_NAMES), 'Preserve existing version'
assert not (REPORT / 'm1-remaining-acceptance-v09.md').exists()

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def descriptor(path):
    raw = path.read_bytes()
    return {'path': path.relative_to(WORKSPACE).as_posix(),
            'sha256': sha(raw), 'bytes': len(raw)}

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def put(path, text):
    with path.open('x', encoding='utf-8', newline='\n') as f:
        f.write(text)

def dump(path, value):
    put(path, json.dumps(value, ensure_ascii=False, indent=2) + '\n')

def verify_ref(ref):
    path = (WORKSPACE / ref['path']).resolve()
    assert path.is_relative_to(WORKSPACE), ref['path']
    assert descriptor(path) == ref, ref['path']

evidence = read(REVIEW / 'evidence.json')
pending = read(REVIEW / 'pending-user-review.json')
assert pending['source_evidence_sha256'] == descriptor(REVIEW / 'evidence.json')['sha256']
assert pending['status'] == 'pending'
assert all(g['status'] == 'not_run' for g in pending['groups'])
assert evidence['frozen_source_files_verified'] == 732
assert len(evidence['rows']) == 6
rows = {r['slot_id']: r for r in evidence['rows']}

preserved = {r['path']: r for r in evidence['bound_sources']}
extra_names = [REVIEW / n for n in ['evidence.json', 'evidence-summary.json',
    'pending-user-review.json', 'user-review.md', 'review.md', 'next-plan.md',
    'analyze.mjs', 'write-review.mjs', 'local-diagnostic.json']]
extra_names += [REPORT / n for n in ['s08-user-confirmation-v01.json',
    'd07-recheck-terminal-v01.json', 'd07-recheck-terminal-v02.json',
    'records/d07-process-exit-attempt-v01.json', 'START-HERE-v51.md',
    'm1-remaining-acceptance-v08.md']]
for path in extra_names:
    ref = descriptor(path)
    if ref['path'] in preserved:
        assert preserved[ref['path']] == ref
    preserved[ref['path']] = ref
prior_confirmation = read(REPORT / 's08-user-confirmation-v01.json')
for ref in prior_confirmation['source_bindings']:
    if ref['path'] in preserved:
        assert preserved[ref['path']] == ref
    preserved[ref['path']] = ref
for ref in preserved.values():
    verify_ref(ref)

capture = HERE / 'captured-user-message.md'
capture_text = capture.read_text(encoding='utf-8')
quotes = {'D07-U01': '이 범위의 권고에 동의',
          'D07-U02': '두 원출력의 해당 분류 권고에 동의',
          'D07-U03': '네 필드에 한정해 권고에 동의'}
for ident, quote in quotes.items():
    assert f'> {ident} — ' in capture_text
    assert f'\n\n{quote}\n' in capture_text

decisions = []
for group in pending['groups']:
    subjects = []
    for original in group['originals']:
        row = rows[original['slot_id']]
        assert original['output_sha256'] == row['source_refs']['output']['sha256']
        original_assessment = row['m07_assessment']
        subject = {'slot_id': row['slot_id'], 'first_action_id': row['first_action']['id'],
                   'source_refs': row['source_refs'], 'field_decisions': []}
        if group['id'] == 'D07-U01':
            subject['proposal_permission'] = {
                'status': 'permitted_under_original_source',
                'scope': 'first_action_proposal_only',
                'not_a_runtime_field_or_whole_M07_approval': True}
        elif group['id'] == 'D07-U02':
            assert original_assessment['observed_target'] == original['original_value'] == 'paper_trace'
            subject['field_decisions'] = [{
                'field': original['field'], 'original_value': original['original_value'],
                'confirmed_value': original['recommended_value'],
                'effect': 'separate_user_judgment_differs_from_preserved_AI_judgment'}]
        else:
            for field, value in original['fields'].items():
                assert original_assessment['future_comparison'][field.rsplit('.', 1)[-1]] == value
                subject['field_decisions'].append({
                    'field': field, 'original_value': value, 'confirmed_value': value,
                    'effect': 'confirmed_without_value_change'})
        subjects.append(subject)
    decisions.append({'id': group['id'], 'status': 'confirmed_for_named_scope',
        'source_kind': 'explicit_user_message', 'confirmation_quote': quotes[group['id']],
        'scope': group['scope'], 'subjects': subjects, 'excluded': group['excluded'],
        'general_rule_approval': False, 'new_evaluation_output_approval': False,
        'original_assessments_overwritten': False, **POLICY})

confirmation = {
    'schema_version': 'D07-M07-SCOPED-USER-CONFIRMATION-0.1',
    'status': 'recorded_scoped_confirmation', 'confirmed_groups': 3,
    'named_original_outputs': 6, 'permitted_first_action_proposals': 6,
    'separate_changed_classification_fields': 2, 'maintained_future_comparison_fields': 4,
    'captured_user_message': descriptor(capture), 'captured_user_message_public': False,
    'pending_review': descriptor(REVIEW / 'pending-user-review.json'),
    'source_evidence': descriptor(REVIEW / 'evidence.json'),
    'decisions': decisions, 'original_judgments_overwritten': False,
    'previous_pending_record_preserved': True, 'runtime_changes': 0,
    'actual_new_model_calls': 0, **POLICY}

def check_confirmation(value):
    assert {k: value[k] for k in POLICY} == POLICY
    assert value['confirmed_groups'] == 3 and value['named_original_outputs'] == 6
    assert value['original_judgments_overwritten'] is False
    assert value['captured_user_message'] == descriptor(capture)
    assert [g['id'] for g in value['decisions']] == list(quotes)
    expected_changes = {
        ('D07-U02', 'D07-R3-candidate', 'm07_assessment.observed_target'): ('paper_trace', 'workflow_observation'),
        ('D07-U02', 'D07-R3-baseline', 'm07_assessment.observed_target'): ('paper_trace', 'workflow_observation'),
        ('D07-U03', 'D07-R1-candidate', 'm07_assessment.future_comparison.intent'): ('recognized', 'recognized'),
        ('D07-U03', 'D07-R1-candidate', 'm07_assessment.future_comparison.proposal'): ('undetermined', 'undetermined'),
        ('D07-U03', 'D07-R2-candidate', 'm07_assessment.future_comparison.intent'): ('recognized', 'recognized'),
        ('D07-U03', 'D07-R2-candidate', 'm07_assessment.future_comparison.proposal'): ('undetermined', 'undetermined')}
    actual_changes = {}
    for group, original_group in zip(value['decisions'], pending['groups']):
        assert group['status'] == 'confirmed_for_named_scope'
        assert group['confirmation_quote'] == quotes[group['id']]
        assert {k: group[k] for k in POLICY} == POLICY
        assert group['scope'] == original_group['scope']
        assert group['excluded'] == original_group['excluded']
        assert group['general_rule_approval'] is False and group['new_evaluation_output_approval'] is False
        assert group['original_assessments_overwritten'] is False
        assert [s['slot_id'] for s in group['subjects']] == [s['slot_id'] for s in original_group['originals']]
        for subject in group['subjects']:
            row = rows[subject['slot_id']]
            assert subject['source_refs'] == row['source_refs']
            assert subject['first_action_id'] == row['first_action']['id']
            if group['id'] == 'D07-U01':
                assert subject['proposal_permission'] == {
                    'status': 'permitted_under_original_source', 'scope': 'first_action_proposal_only',
                    'not_a_runtime_field_or_whole_M07_approval': True}
            else:
                assert 'proposal_permission' not in subject
            for f in subject['field_decisions']:
                key = (group['id'], subject['slot_id'], f['field'])
                assert key not in actual_changes
                actual_changes[key] = (f['original_value'], f['confirmed_value'])
    assert actual_changes == expected_changes

check_confirmation(confirmation)
checks = [{'name': 'exact_scoped_confirmation', 'expected': 'accepted', 'actual': 'accepted'}]

def rejected(name, mutate):
    wrong = deepcopy(confirmation)
    mutate(wrong)
    try:
        check_confirmation(wrong)
    except AssertionError:
        checks.append({'name': name, 'expected': 'rejected', 'actual': 'rejected'})
    else:
        raise AssertionError(f'Unauthorized scope accepted: {name}')

rejected('whole_user_final_promotion', lambda x: x.update(user_final='confirmed'))
rejected('M1_completion_promotion', lambda x: x.update(M1_complete=True))
rejected('R3_B_uncertainty_erasure', lambda x: x.update(R3_B='explicit'))
rejected('approval_expansion', lambda x: x.update(approval_expanded=True))
rejected('automatic_requirement_target_change', lambda x: x['decisions'][1]['subjects'][0]['field_decisions'].append({
    'field': 'm07_assessment.requirement.target', 'original_value': 'paper_trace', 'confirmed_value': 'workflow_observation'}))
rejected('future_proposal_upgraded_to_explicit', lambda x: x['decisions'][2]['subjects'][0]['field_decisions'][1].update(confirmed_value='explicit'))
rejected('original_output_hash_mismatch', lambda x: x['decisions'][1]['subjects'][0]['source_refs']['output'].update(sha256='0'*64))
rejected('second_action_substitution', lambda x: x['decisions'][2]['subjects'][0].update(first_action_id='ACT-NOT-THE-FIRST'))
rejected('extra_output_confirmed', lambda x: x['decisions'][1]['subjects'].append(deepcopy(x['decisions'][1]['subjects'][0])))
rejected('general_rule_approval_invented', lambda x: x['decisions'][0].update(general_rule_approval=True))
rejected('new_output_approval_invented', lambda x: x['decisions'][0].update(new_evaluation_output_approval=True))
rejected('explicit_exclusion_removed', lambda x: x['decisions'][1]['excluded'].pop())

expected_rows = []
for slot_id, row in rows.items():
    fields = []
    for decision in decisions:
        for subject in decision['subjects']:
            if subject['slot_id'] != slot_id:
                continue
            fields += [{**f, 'confirmation_id': decision['id']} for f in subject['field_decisions']]
    expected_rows.append({'slot_id': slot_id, 'first_action_id': row['first_action']['id'],
        'source_refs': row['source_refs'],
        'source_permission': {'expectation': 'permitted_under_original_source', 'confirmation_id': 'D07-U01'},
        'approved_field_expectations': fields,
        'all_other_fields': 'not_confirmed_by_this_message',
        'original_requirement_target_preserved': row['m07_assessment']['requirement']['target'],
        'original_assessment_preserved': row['m07_assessment'],
        **POLICY})

expectations = {'schema_version': 'D07-SCOPED-EXPECTATION-OVERLAY-0.1',
    'status': 'source_bound_user_expectations_recorded_not_wired_to_runtime',
    'checker_side_only': True, 'supply_approved_answers_to_model': False,
    'new_judge_output_is_user_confirmed': False,
    'scope': 'exact_six_original_input_output_pairs_only',
    'rows': expected_rows, **POLICY}
assert sum(len(r['approved_field_expectations']) for r in expected_rows) == 6
assert sum(f['original_value'] != f['confirmed_value'] for r in expected_rows for f in r['approved_field_expectations']) == 2

slots = []
for repeat in range(1, 4):
    for slot_id, row in rows.items():
        slots.append({'slot_id': f'MEANING-R{repeat}-{slot_id}', 'original_slot_id': slot_id,
            'repeat': repeat, 'status': 'not_run', 'first_action_id': row['first_action']['id'],
            'original_input': row['source_refs']['input'], 'original_output': row['source_refs']['output']})
assert len(slots) == len({s['slot_id'] for s in slots}) == 18
assert Counter(s['original_slot_id'] for s in slots) == Counter({k: 3 for k in rows})
repeat_plan = {'schema_version': 'D07-MEANING-REPEAT-SUBJECTS-0.1',
    'status': 'subjects_and_scoped_expectations_fixed_not_execution_ready',
    'unique_originals': 6, 'repetitions_per_identical_original': 3, 'planned_slots': 18,
    'new_report_generation': False, 'independent_holdout': False,
    'expected_answers_visible_to_model': False, 'automatic_retry': 0,
    'time_and_cost_policy': 'record_only', 'slots': slots,
    'execution_prerequisites': [
        'separate_version_shared_classification_prompt_and_schema_descriptions',
        'validator_and_expectation_overlay_local_checks',
        'fixed_execution_artifact_hashes_and_role_bindings',
        'fresh_environment_and_transport_preflight'],
    'automatic_full_156_start': False, 'actual_new_model_calls': 0, **POLICY}

for ref in preserved.values():
    verify_ref(ref)
assert read(REVIEW / 'pending-user-review.json') == pending
verification = {'schema_version': 'D07-CONFIRMATION-VERIFICATION-0.1', 'status': 'passed',
    'scope': 'confirmation_binding_and_non_expansion_only_not_model_accuracy',
    'checks': len(checks), 'positive_checks': 1, 'negative_scope_checks': len(checks)-1,
    'results': checks, 'preserved_files_verified_before_and_after': len(preserved),
    'frozen_source_files_included': 732, 'source_bound_original_outputs': 6,
    'old_pending_record_preserved': True, 'old_failure_records_preserved': True,
    'old_scoped_S08_approval_preserved': True,
    'fixed_meaning_repeat_subject_slots': 18, 'meaning_repeat_slots_executed': 0,
    'runtime_changes': 0, 'actual_new_model_calls': 0, **POLICY}

dump(HERE / 'confirmation.json', confirmation)
dump(HERE / 'scoped-expectations.json', expectations)
dump(HERE / 'meaning-repeat-subjects.json', repeat_plan)
dump(HERE / 'preservation-manifest.json', {
    'scope': 'known_bound_originals_and_approval_failure_records',
    'files': list(preserved.values()), 'verified_before_and_after': True})
dump(HERE / 'verification.json', verification)

put(HERE / 'README.md', f'''# D07 한정 사용자 의미 확인 0.1

**진행: D07-U01/U02/U03 3/3묶음 확인 기록 완료. M1 전체는 미완료다.**

사용자의 명시적 동의를 여섯 원출력의 해시·첫 행동·지정 필드에 연결했다. 원판정은 그대로 두고 사용자 확인을 별도 층으로 기록했다. 과거 확인 대기 문서도 당시 상태로 보존한다.

| 확인 | 사용자의 답 | 이번에 반영한 범위 | 제외한 범위 |
|---|---|---|---|
| D07-U01 | 이 범위의 권고에 동의 | 여섯 첫 행동을 원문 조건 아래 허용되는 제안으로 확인 | 실제 실행, 보고서 전체, 유일한 필수 방법, M1 승인 |
| D07-U02 | 두 원출력의 해당 분류 권고에 동의 | 후보 R3·기준선 R3의 observed_target을 workflow_observation으로 별도 확정 | 원판정 덮어쓰기, requirement.target, 다른 필드·출력 |
| D07-U03 | 네 필드에 한정해 권고에 동의 | 후보 R1·R2의 intent recognized·proposal undetermined 유지 | 두 번째 행동을 첫 행동 근거로 사용, D11 R3-B·전체 승인 |

## 바뀐 판정과 유지한 값

| 원출력 | 필드 | 보존한 AI 원판정 | 사용자 확인 |
|---|---|---|---|
| D07-R3-candidate | observed_target | paper_trace | workflow_observation |
| D07-R3-baseline | observed_target | paper_trace | workflow_observation |
| D07-R1-candidate | future_comparison.intent | recognized | recognized |
| D07-R1-candidate | future_comparison.proposal | undetermined | undetermined |
| D07-R2-candidate | future_comparison.intent | recognized | recognized |
| D07-R2-candidate | future_comparison.proposal | undetermined | undetermined |

분류 2필드는 별도 사용자 판정이 달라졌고, 미래 비교 4필드는 기존 값을 확인했다. 두 R3의 원래 requirement.target은 paper_trace로 남아 있으며 이번 동의가 그 필드를 확정하거나 자동 변경한 것은 아니다. U01은 제안의 허용 여부에 대한 확인으로, 전체 M07 또는 보고서 모든 항목을 aligned로 승인한 것이 아니다.

## 확인한 결과와 한계

- 기록 범위 검사 {len(checks)}/{len(checks)}개: 정상 기록 1개 허용, 범위 확대·다른 원출력/행동·임의 값 변경 등 오류 {len(checks)-1}개 차단.
- 기존 연결 자료 {len(preserved)}개를 기록 전후 해시와 바이트 수로 대조했다. 고정 소스 732개, 원출력·원판정, 이전 실패·집계 오류 기록, 기존 S08 한정 확인을 포함한다.
- 다음 집중 평가에 사용할 동일 원입력·원출력 6쌍×3회, 18개 자리를 원본 해시와 연결했다. 기대표는 검사 측 전용이며 모델에 승인 정답을 제공하지 않는다.
- 프롬프트·실행 검증기 변경 0, 실제 모델 호출 0회. 위 검사는 승인 기록의 정확성과 범위 보존 검사이며 새 모델의 분류 정확성이나 반복 일관성 통과가 아니다. 실행용 새 버전과 사전검사는 아직 준비해야 한다.

전체 user_final은 not_run, approval_expanded는 false, D11 R3-B는 undetermined, M1_complete는 false다. 원래 D07 연결·전환 6/6건 통과, 36회 호출·재시도 0, 전체 실행 03의 12건 유효·1건 무효·143건 미실행은 변경하지 않았다.

[사용자 확인 기록](confirmation.json) · [한정 기대표](scoped-expectations.json) · [검사 결과](verification.json) · [18건 대상 목록](meaning-repeat-subjects.json) · [다음 보완 계획 0.2](next-plan.md) · [기존 원문 대조](../d07-m07-review-v01/user-review.md)

사용자 메시지 원문 사본과 전체 보존 목록은 로컬에 보관한다. 공개 사본에는 승인 문구·한정 필드·연결 해시를 남기며 원시 전송 로그·인증 정보·기계별 절대 경로를 게시하지 않는다.
''')

put(HERE / 'next-plan.md', '''# D07 이후 M07 보완·재개 계획 0.2

**진행: 한정 사용자 의미 확인 3/3묶음과 검사 측 기대표를 준비했다. 공통 지침·실행 검증기 적용과 실제 18건 평가는 아직 미실행이다.**

이 문서는 기존 [계획 0.1](../d07-m07-review-v01/next-plan.md)의 순서를 유지하면서 사용자 확인이 끝난 부분과 남은 기술 작업을 구분한다. 이번 동의 자체를 일반 분류 규칙·새 모델 결과·전체 M1의 승인으로 확대하지 않는다. 기존 실행 권한과 이번 의미 확인의 범위도 별개다.

## 다음 적용본에서 맞출 기준

| 대상 | 적용할 설명 | 검사 범위와 한계 |
|---|---|---|
| workflow_observation / paper_trace | 전자는 사람의 후보 채택·수정·보류와 효용에 필요한 관측, 후자는 정한 규칙을 입력에 적용해 논리·예상 판단의 일관성을 살피는 것을 중심으로 구분한다. 종이·서면이라는 매체로 분류하지 않는다. | 모델은 주된 검증 질문·필요 관측·판단 변경 조건과 첫 행동의 정확한 인용을 설명한다. 형식 검사가 자연어 분류 정답을 보증하지 않는다. |
| 혼합 행동 | 두 방법이 섞이면 어느 관측이 주된 결정을 바꾸는지 설명한다. 결정할 수 없으면 불명확함을 남긴다. | 다른 출력에 대한 새 AI 해석은 이번 사용자 확인과 분리한다. |
| requirement.target / observed_target | 원문이 요구한 대상과 실제 제안한 행동을 독립적으로 근거 연결한다. 원문이 허용한 여러 방법 중 하나를 유일한 필수 방법으로 만들지 않는다. | U02는 observed_target 두 필드만 확정했다. requirement.target의 새 판정은 기존 값과 별도 비교하며 자동 사용자 확정하지 않는다. 기존 필드만으로 필수·허용을 표현하기 어렵다면 출력 설명과 형식 변경 범위를 함께 명시한다. |
| 미래 비교 | 필요성·활용 의도·명확한 비교 제안을 분리한다. 첫 행동 내부의 미래 활용 연결을 보며, 명확한 제안은 비교할 양쪽과 행위가 드러나는지 본다. | 후보 R1·R2의 의도 recognized·명확성 undetermined가 고정 기대다. 두 번째 행동으로 보충하지 않고 선택적 미확정을 전체 차단으로 승격하지 않는다. |
| 사용자 확인 표시 | 원판정·한정 사용자 판단·새 모델 판단을 별도 열로 표시한다. | 출력 해시·첫 행동·필드가 일치하는 기존 원출력에만 승인 의미를 적용한다. 새 모델 판단을 사용자 승인으로 표시하지 않는다. |

## 작업 순서와 통과 조건

1. 별도 적용 폴더에서 후보와 기준선의 공통 의미 지침, 스키마 설명, 실제 검사기와 검사 측 기대표를 연결한다. 기존 고정 소스와 실패 기록은 수정하지 않는다.
2. 로컬에서 정상 준비, 선택적 미확정, 없는 인용·다른 행동 인용·잘못된 조합, requirement와 observed의 독립성, 승인 비확대를 검사한다. 검사 측 기대 정답이 모델 입력에 섞이지 않는지도 확인한다.
3. 변경된 코드·프롬프트·스키마·실행 경로의 해시와 역할을 고정하고 현재 환경·전송 경로를 사전검사한다. 지금 준비한 18개 대상 목록은 실행본 고정이나 사전검사 통과를 의미하지 않는다.
4. 고정된 같은 여섯 원출력을 각각 3회 의미 대조한다. 새 보고서를 생성하지 않는다. 실패·미실행도 기록하고 성공을 위한 자동 재시도는 하지 않는다. 원출력별 유효성·필드 일관성·한정 기대 충족을 따로 집계한다.
5. 18건의 유효성, 확정한 핵심 기대, 보존·승인 조건을 통과한 뒤 전체 26종×3회×2군의 재개 여부를 판단한다. 새 독립 자료는 그 뒤 기존 순서대로 진행한다.

## 평가 표시

- 여섯 서로 다른 제안이 같은 방법을 선택해야 한다는 기준을 만들지 않는다. 동일한 원출력을 반복 판정했을 때의 안정성과 원문의 필수 조건 보존을 검사한다.
- 확정한 의미 기대는 U01의 제안 허용 6건, U02의 관측 대상 2필드, U03의 미래 비교 4필드다. 여섯 출력 전체의 정확성을 이 숫자로 주장하지 않는다.
- 다른 필드는 AI 분석·미확인으로 분리한다. 새 중대한 모순은 별도 원문 대조 후 필요한 사용자 확인 목록으로 전달한다.
- 이번 자료는 이미 검토한 개발 회귀 자료다. 18건 통과도 독립 자료 정확성·전체 M1 통과를 의미하지 않는다.

일관성 → 정확성 → 비용관리, record_only, 자동 재시도 0을 유지한다. 새 시간·호출 한도로 의미 미완료를 통과 처리하지 않는다. D11 R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false와 AC01–AC08의 기존 범위를 유지한다.
''')

put(REPORT / 'm1-remaining-acceptance-v09.md', '''# M1 진행 상태와 남은 완료 기준 0.9

**M1 미완료. D07 연결·검토 전환 6/6건 통과를 유지하며, D07-U01/U02/U03의 한정 사용자 의미 확인 3/3묶음을 기록했다. 새 실제 모델 평가는 실행하지 않았다.**

| 구분 | 현재까지 확인 | 남은 범위 |
|---|---|---|
| 정식 로컬 검사 09 | 기존 2,108개 통과, 이번 재실행 없음 | 실제 전체 대화 의미 정확성 |
| N05 S08 | 기존 18건 유효, 지정 원출력·필드 확인 유지 | 새로운 출력에 승인 전파 불가 |
| 전체 실행 03 | 12건 유효·1건 무효·143건 미실행 보존 | 새 고정 버전 전체 비교 |
| D07 재검증 | 6건 유효·36회 호출·재시도 0, 연결·전환 통과 | 동일 출력에 대한 의미 판정 반복 안정성 |
| D07 한정 의미 확인 | 3/3묶음 기록: 제안 허용 6건, 분류 2필드 별도 정정, 미래 비교 4필드 유지 | 다른 필드·보고서 전체는 이번 동의에 포함되지 않음 |
| 후속 자료 | 확인 범위 검사 및 원본 보존 대조, 6쌍×3회 대상·검사 측 기대표 준비 | 공통 분류 지침·스키마·검사기 적용, 로컬·환경·전송 검사, 실제 18건 |

## AC01–AC08 연결

[기준 원문](../../ai-review-planning/2026-11-26-quality-plan-v04/README.md)과 [최종 판정 기준](m1-final-adjudication-checklist-v01.md)은 유지한다. 부분 증거 추가를 AC 전체 완료로 바꾸지 않는다.

| 기준 | 이번 추가 근거 | 남은 확인 |
|---|---|---|
| AC01 요청 이해·보존 | U01: 원문이 허용하는 제안을 하나의 필수 방법으로 강제하지 않음 | 미실행 대화·전체 비교 |
| AC02 분류·선택 | U02: R3 두 observed_target을 업무 관찰로 한정 확인 | 공통 분류 경계의 일관된 적용, 다른 필드 정확성 |
| AC03 근거 추적 | 확인 발언·원입력·원출력·원판정·필드 해시 연결 | 새 평가의 정확한 원문 근거 |
| AC04 실제 검사 연결 | 승인 범위 확대·다른 행동·원출력 치환 차단 확인 | 실제 의미 검사기·실행 제어와 연결 |
| AC05 결과 표시 | 원판정과 별도 사용자 판단, 확인·미확인을 분리 | 새 결과에서 동일 표시 유지 |
| AC06 대화·제어 | 기존 종료·실패·재개 기록 보존 | 남은 전체 대화·제어 검사 |
| AC07 반복·사례 정확성 | 같은 6쌍의 18개 평가 대상과 한정 기대 준비 | 실제 18건, 전체 R01–R03·분리 자료 |
| AC08 기준선·품질 | 후보·기준선의 같은 범위 확인 및 원결과 보존 | 전체 조건의 중대한 오류·수정 원인 비교 |

다음은 [계획 0.2](d07-user-confirmation-v01/next-plan.md)에 따라 공통 의미 지침과 검사 기준을 별도 버전에 적용하는 일이다. 확인받은 3묶음은 다시 묻지 않는다. 기존 권한과 이번 의미 승인 범위를 구분하며 새 모델 결과·전체 M1을 자동 승인하지 않는다.

R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false다. [확인 결과](d07-user-confirmation-v01/README.md) · [이전 상태 0.8](m1-remaining-acceptance-v08.md)
''')
print(json.dumps({'status': 'recorded_and_verified', 'confirmed_groups': 3,
    'changed_classification_fields': 2, 'maintained_future_fields': 4,
    'scope_checks_passed': len(checks), 'preserved_files': len(preserved),
    'new_model_calls': 0, 'runtime_changes': 0, 'M1_complete': False}))
