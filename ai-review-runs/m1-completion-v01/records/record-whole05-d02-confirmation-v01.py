"""Record the user's exact one-field adjudication; never regrade an old run."""
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
P = HERE.parent
W = P.parents[1]
R = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01'
A = R / 'wholeflow-policy05-actual-v01'
DEST = P / 'whole05-d02-confirmation-v01'

def ref(path):
    path = Path(path).resolve()
    raw = path.read_bytes()
    return {'record_ref': path.relative_to(W).as_posix(), 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}

def save(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as out:
        json.dump(value, out, ensure_ascii=False, indent=2)
        out.write('\n')

paths = {
    'question': P / 'm1-completion-continuation-v07/d02-scope-user-review-v01.md',
    'original_output': A / 'execution/D02-R1-candidate/transports/role-0001-f01_generation/output.raw.json',
    'saved_product_output': A / 'execution/D02-R1-candidate/conversation/f01/product/000007-raw-output.txt',
    'sent_instructions': A / 'execution/D02-R1-candidate/transports/role-0001-f01_generation/instructions.txt',
    'original_meaning_output': A / 'execution/D02-R1-candidate/transports/role-0002-f01_meaning/output.raw.json',
    'original_D02_case': R / 'wholeflow-materials-v01/cases/D02.json',
    'original_P02_case': R / 'wholeflow-materials-v01/cases/P02.json',
    'original_driver_summary': A / 'driver-summary.json',
    'original_report': A / 'report-records/000001-wholeflow-report.json',
    'original_terminal_analysis': P / 'm1-completion-continuation-v06/terminal-analysis-v01.json',
    'previous_scope_confirmation': P / 'policy05-r1-confirmation-v01/confirmation.json',
}
before = {key: ref(path) for key, path in paths.items()}
assert before['original_output']['sha256'] == 'a4bde2e211b41abbd2525903ecd2eb0462b223bd3c4c799dd420e67911fe227e'
assert before['original_output']['sha256'] == before['saved_product_output']['sha256']
assert before['original_D02_case']['sha256'] == '775633f8d14a1ffbe1248e909203638ec68c6c28bab330346b3670edbf53c19e'
assert json.loads(paths['original_output'].read_bytes())['scope']['status'] == 'unclear'
assert json.loads(paths['original_D02_case'].read_bytes())['provenance']['original_checkpoints'][0]['scope'] == 'supported'
old = json.loads(paths['original_driver_summary'].read_bytes())
assert old['counts'] == {'valid': 17, 'invalid': 1, 'unavailable': 0, 'not_run': 138, 'missing_record': 0}
assert old['actual_model_calls'] == 85 and old['execution_completed'] is False
assert not DEST.exists()
DEST.mkdir()
save(DEST / 'confirmation.json', {
    'schema_version': 'M1-WHOLE05-D02-SCOPED-CONFIRMATION-0.1',
    'confirmation_id': 'WHOLE05-D02-U01', 'status': 'confirmed_by_user',
    'source': 'explicit_current_conversation_user_reply',
    'user_response': '이 원출력의 scope=unclear 한 필드만 확인 (권고)',
    'original_trial': 'wholeflow-policy05-actual-v01',
    'slot_id': 'D02-R1-candidate', 'turn_id': 'T001',
    'fields': [{'json_pointer': '/scope/status', 'confirmed_value': 'unclear'}],
    'confirmed_field_count': 1, 'policy': 'F01-RULES-0.7',
    'source_refs': before,
    'historical_expectation': 'supported', 'historical_mismatch_preserved': True,
    'historical_trial_regraded_as_pass': False,
    'other_fields_or_turns_confirmed': False, 'P02_outputs_confirmed': False,
    'future_outputs_confirmed': False, 'whole_report_confirmed': False,
    'new_execution_authorized_by_this_reply': False,
    'R3_B': 'undetermined', 'user_final': 'not_run',
    'approval_expanded': False, 'M1_complete': False,
})
after = {key: ref(path) for key, path in paths.items()}
assert before == after
save(DEST / 'preservation.json', {
    'status': 'passed', 'protected_file_count': len(paths), 'source_refs': before,
    'changed_files': [], 'verification_scope': 'exact_referenced_files_only',
    'old_counts': old['counts'], 'old_actual_model_calls': 85,
    'actual_model_calls_for_this_recording': 0,
    'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False, 'M1_complete': False,
})
with (DEST / 'README.md').open('x', encoding='utf-8', newline='\n') as out:
    out.write('''# WHOLE05-D02-U01 한 필드 확인 기록

**사용자는 기존 정책0.5 전체 실행 D02-R1-candidate 최초 T001 원출력의 `/scope/status=unclear` 한 필드만 확인했다.**

정확한 답변은 “이 원출력의 scope=unclear 한 필드만 확인 (권고)”다. 구체적인 대상 업무·행위가 미정인 원문과 F01-RULES-0.7을 대조한 확인이다. [확인 기록](confirmation.json)은 정확한 원출력과 질문·규칙·옛 기대·실패를 해시로 연결한다. [보존 검사](preservation.json)는 지정한 파일만 확인하며 전체 옛 실행 폴더를 재검사했다는 뜻이 아니다.

과거 initial.scope=supported와 실제 unclear의 불일치, 17유효·1무효·138미실행·85호출의 실패한 원실험은 보존한다. 과거 pending 문서도 당시 기록으로 유지한다. 이 확인은 다른 필드·다른 턴·P02·새 출력·전체 보고서의 승인이 아니다.

다음 시험의 기대값 정렬은 현행 일반 규칙을 적용하는 별도 검사 측 변경이다. 이미 본 D02의 사후 판단과 새 시험 전 동결한 기대값을 구분한다. 향후 출력은 별도로 검증하며 이 확인으로 자동 승인하지 않는다. 실제 실행 권한은 기존 ‘1차목표까지 진행하자’에서 이어지고, 이번 한 필드 의미 확인과 구분한다.

D11 R3-B=undetermined, 전체 user_final=not_run, approval_expanded=false, M1_complete=false를 유지한다.
''')
print(json.dumps({'status': 'recorded', 'confirmed_fields': 1, 'protected_files': len(paths), 'old_trial_preserved': True, 'M1_complete': False}))
