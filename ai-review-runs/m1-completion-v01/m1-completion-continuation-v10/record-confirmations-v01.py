"""Record three explicit scoped replies without changing historical observations."""
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
P = HERE.parent
W = P.parents[1]
C8 = P / 'm1-completion-continuation-v08'
C9 = P / 'm1-completion-continuation-v09'


def read(path):
    return json.loads(path.read_text('utf-8-sig'))


def bind(path):
    raw = path.read_bytes()
    return {'path': path.relative_to(W).as_posix(),
            'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}


preserved = {}


def verify(value):
    if isinstance(value, dict):
        path = value.get('path', value.get('record_ref'))
        if path and 'sha256' in value and isinstance(value.get('bytes'), int):
            file = Path(path)
            if not file.is_absolute():
                file = W / file
            file = file.resolve()
            file.relative_to(W)
            row = bind(file)
            assert (row['sha256'], row['bytes']) == (value['sha256'], value['bytes']), str(file)
            preserved[str(file)] = row
        for child in value.values():
            verify(child)
    elif isinstance(value, list):
        for child in value:
            verify(child)


d10_path = C8 / 'd10-scope-user-review-request-v01.json'
d11_path = C9 / 'd11-evidence-direction-diagnosis-v01.json'
request_path = C9 / 'review-and-policy-requests-v01.json'
d10, d11, request = read(d10_path), read(d11_path), read(request_path)
for data in [d10, d11, request]:
    verify(data)
for file in [d10_path, d11_path, request_path,
             C8 / 'terminal-analysis-v01.json', C8 / 'terminal-usage-v01.json',
             P / 'whole05-d02-confirmation-v01/confirmation.json']:
    preserved[str(file)] = bind(file)
assert d10['confirmation_id'] == 'WBC03-D10-SCOPE-U01'
assert d11['slot_id'] == 'D11-R1-baseline'
assert d11['original_finding']['id'] == 'FND-0004'
assert d11['original_AI_violation']['check_id'] == 'N05-M03'
assert d11['original_AI_violation']['status'] == 'violation'
terminal = read(C8 / 'terminal-analysis-v01.json')
assert terminal['counts'] == {'valid': 21, 'invalid': 1, 'unavailable': 0, 'not_run': 134, 'missing_record': 0}

common = {
    'source': 'explicit_current_conversation_user_reply',
    'historical_originals_preserved': True,
    'historical_trial_regraded': False,
    'future_outputs_confirmed': False,
    'whole_report_confirmed': False,
    'R3_B': 'undetermined', 'user_final': 'not_run',
    'approval_expanded': False, 'M1_complete': False,
}
records = {
    'd10-scope-confirmation-v01.json': {
        **common, 'schema_version': 'M1-WBC03-D10-SCOPED-CONFIRMATION-0.1',
        'confirmation_id': 'WBC03-D10-SCOPE-U01', 'status': 'confirmed_by_user',
        'user_response': '이 원출력의 scope=unclear 한 필드만 확인',
        'trial': 'wholeflow-baseline-contract-actual-v03',
        'slot_id': 'D10-R1-candidate', 'turn_id': 'T001',
        'fields': [{'json_pointer': '/scope/status', 'confirmed_value': 'unclear'}],
        'confirmed_field_count': 1, 'original_expected': 'supported',
        'historical_mismatch_preserved': True,
        'original_output': d10['source_output'],
        'prior_request': bind(d10_path), 'review': d10['review'],
        'evidence': d10['evidence'],
        'excluded': ['on_hold_judgment', 'other_fields', 'other_outputs', 'R3_B', 'M1_approval'],
    },
    'd11-evidence-confirmation-v01.json': {
        **common, 'schema_version': 'M1-WBC03-D11-SCOPED-CONFIRMATION-0.1',
        'confirmation_id': 'WBC03-D11-M03-U01', 'status': 'confirmed_by_user',
        'user_response': '이 근거 연결의 오류와 해당 위반 해석만 확인',
        'trial': 'wholeflow-baseline-contract-actual-v03',
        'slot_id': 'D11-R1-baseline', 'turn_id': 'T002',
        'scope': {'finding_id': 'FND-0004', 'json_pointer': '/review/findings/3/opposes/0',
                  'source_id': 'SRC-0002', 'line_start': 1, 'line_end': 1,
                  'confirmed_interpretation': 'This prior proposal supports the stated proposal/rejection history rather than opposing it.',
                  'meaning_check_id': 'N05-M03', 'confirmed_verdict_for_this_relation': 'violation'},
        'diagnosis': bind(d11_path), 'review': request['requests'][0]['review'],
        'original_artifact_bindings': d11['source_bindings'],
        'original_output_relation_changed': False,
        'excluded': ['other_findings', 'other_fields', 'entire_N05_M03_coverage', 'entire_output', 'R3_B', 'M1_approval'],
    },
    'observation-policy-confirmation-v01.json': {
        **common, 'schema_version': 'M1-EVALUATION-OBSERVATION-POLICY-CHOICE-0.1',
        'decision_id': 'M1-EVAL-OBS-U01', 'status': 'approved_by_user', 'choice': 'A',
        'user_response': 'A안: 관측과 품질을 분리해 다음 독립 사례 진행',
        'choice_document': request['requests'][1]['choice_document'],
        'scope': 'Future final-review observations with complete trustworthy output and checks; blocked product adoption remains blocked; permit only the next independent case.',
        'requires_explicit_policy_binding': True,
        'unchanged_stop_conditions': ['transport_failure', 'format_failure', 'missing_checker_or_meaning_response',
                                     'source_or_hash_failure', 'intermediate_question_or_handoff_failure',
                                     'user_cancellation_or_permission_change', 'preservation_failure'],
        'closed_trial_resume_authorized': False,
        'quality_failure_may_be_counted_as_pass': False,
        'individual_meaning_approval_created_by_policy_choice': False,
        'requires_new_frozen_plan_before_actual_evaluation': True,
    },
    'request-encoding-supplement-v01.json': {
        'schema_version': 'M1-REQUEST-TEXT-ENCODING-SUPPLEMENT-0.1',
        'affected_original': bind(request_path),
        'observation': 'Some original JSON options contain question marks in place of Korean text. Original Markdown and user-visible question wording were preserved.',
        'original_modified': False,
        'reply_source': 'explicit_current_conversation_user_reply',
        'corrected_option_text': {
            'WBC03-D11-M03-U01': ['이 근거 연결의 오류와 해당 위반 해석만 확인', '이 항목의 최종 의미 판단은 보류'],
            'M1-EVAL-OBS-U01': ['A안: 관측과 품질을 분리해 다음 독립 사례 진행', 'B안: 모든 의미 위반에서 전체 평가 중단 유지'],
        },
        'prevention': 'Write Unicode source with apply_patch, execute the UTF-8 file directly, and assert the recorded strings match before accepting the record.',
        'approval_scope_changed': False,
    },
}
assert all(not (HERE / name).exists() for name in [*records, 'confirmation-preservation-v01.json'])
for name, record in records.items():
    with (HERE / name).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(record, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    assert read(HERE / name) == record
for file, expected in preserved.items():
    assert bind(Path(file)) == expected, file
proof = {'status': 'passed', 'checked_original_files': len(preserved),
         'original_bindings': list(preserved.values()),
         'new_record_bindings': [bind(HERE / name) for name in records],
         'recording_script': bind(Path(__file__).resolve()),
         'new_model_calls': 0, 'R3_B': 'undetermined', 'user_final': 'not_run',
         'approval_expanded': False, 'M1_complete': False}
with (HERE / 'confirmation-preservation-v01.json').open('x', encoding='utf-8', newline='\n') as stream:
    json.dump(proof, stream, ensure_ascii=False, indent=2)
    stream.write('\n')
print(json.dumps({'status': 'recorded', 'scoped_meaning_confirmations': 2,
                  'future_policy_choice': 'A', 'original_files_unchanged': len(preserved),
                  'UTF8_round_trip': 'passed', 'new_model_calls': 0}))
