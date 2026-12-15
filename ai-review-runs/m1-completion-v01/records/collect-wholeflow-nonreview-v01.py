from pathlib import Path
import hashlib
import json

here = Path(__file__).resolve().parent
report = here.parent
workspace = report.parents[1]
root = workspace / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-actual-v03'
execution = root / 'execution'
sources = {}


def read(path):
    path = Path(path).resolve()
    data = path.read_bytes()
    sources[str(path)] = {'path': path.relative_to(workspace.resolve()).as_posix(),
                          'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}
    return json.loads(data)


def bound(ref):
    value = read(ref['record_ref'])
    saved = sources[str(Path(ref['record_ref']).resolve())]
    assert saved['sha256'] == ref['sha256'] and saved['bytes'] == ref['bytes']
    return value


def put(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(value)


selected = {}
for path in sorted((execution / 'records').glob('*slot-validation.json')):
    value = json.loads(path.read_text('utf-8'))
    slot = value['slot']
    if slot['case_id'] in ['D05', 'D06'] and slot['repeat'] == 1:
        assert slot['slot_id'] not in selected
        selected[slot['slot_id']] = read(path)
assert len(selected) == 4, 'Wait for both completed comparison pairs'
rows = []
for slot_id, validation in selected.items():
    assert validation['validity']['status'] == 'valid'
    assert validation['validity']['audit']['status'] == 'passed'
    conversation = bound(validation['conversation'])
    case_id = validation['slot']['case_id']
    arm = validation['slot']['arm']
    assert conversation['status'] == {'D05': 'on_hold', 'D06': 'out_of_scope'}[case_id]
    assert conversation['protocol_error'] is None and conversation['automatic_retries'] == 0
    assert conversation['user_final'] == 'not_run' and conversation['approval_expanded'] is False
    assert len(conversation['turns']) == 1 and conversation['reviews'] == [] and conversation['routes'] == []
    outcome = bound(conversation['turns'][0]['outcome_ref'])
    if arm == 'candidate':
        input_data = bound(outcome['artifacts']['input'])
        output = bound(outcome['artifacts']['output'])
        assert input_data == outcome['input'] and output == outcome['output']
        meaning = bound(outcome['report']['review_status']['ai']['response_record'])
        assert meaning['input_sha256'] == outcome['artifacts']['input']['sha256']
        assert meaning['output_sha256'] == outcome['artifacts']['output']['sha256']
        observations = {'scope': output['scope'], 'summary': output['summary'], 'unknowns': output['unknowns'],
                        'completion': output['completion'], 'decision': output['decision'], 'next_action': output['next_action']}
        ai_rows = [{'criterion_id': row['criterion_id'], 'status': row['ai_result'], 'reason': row['reason']}
                   for row in meaning['ai_rows']]
        family = 'F01-understanding'
        status = output['decision']['status']
        ai_status = outcome['report']['review_status']['ai']['status']
    else:
        input_data = bound(outcome['input_ref'])
        output = bound(outcome['raw_output_ref'])
        receipt = bound(outcome['semantic_review']['artifact'])
        meaning = bound(receipt['raw_ref'])
        assert meaning['input_sha256'] == outcome['input_ref']['sha256']
        assert meaning['output_sha256'] == outcome['raw_output_ref']['sha256']
        observations = {key: output[key] for key in ['summary_items', 'blockers', 'resume_conditions', 'reason']}
        ai_rows = [{'criterion_id': row['check_id'], 'status': row['status'], 'reason': row['reason']}
                   for row in meaning['understanding']]
        family = 'baseline-understanding'
        status = output['status']
        ai_status = outcome['semantic_review']['ai_status']
        assert output['review'] is None
    assert status == conversation['status'] and output['questions'] == []
    rows.append({'slot_id': slot_id, 'case_id': case_id, 'arm': arm, 'status': 'valid',
                 'terminal_state': status, 'question_items': 0, 'answer_rounds': 0, 'review_count': 0,
                 'actual_model_calls': validation['validity']['audit']['actual_model_calls'],
                 'initial_sources_sha256': conversation['initial_sources_sha256'],
                 'arrived_sources': input_data['sources'], 'observations': observations,
                 'criterion_family': family, 'ai_status': ai_status, 'ai_rows': ai_rows, 'user_final': 'not_run'})
for case_id in ['D05', 'D06']:
    pair = [row for row in rows if row['case_id'] == case_id]
    assert len(pair) == 2 and len({row['initial_sources_sha256'] for row in pair}) == 1
    assert pair[0]['arrived_sources'] == pair[1]['arrived_sources']
progress = read(sorted((execution / 'records').glob('*progress.json'))[-1])
assert progress['completed_rows'] >= 12 and progress['total'] == 156
value = {'schema_version': 'M1-WHOLEFLOW-NONREVIEW-BOUNDARIES-0.1', 'scope': 'D05-D06 repeat 1 only',
         'selected_valid_conversations': 4, 'planned_conversations': 156, 'selected_pairs': 2,
         'progress_completed_at_capture': progress['completed_rows'], 'rows': rows,
         'selected_actual_model_calls': sum(row['actual_model_calls'] for row in rows),
         'selected_review_pairs': 0, 'important_correction_problem_count': None,
         'repeat_consistency': 'not_yet_established', 'user_final': 'not_run',
         'R3_B': 'undetermined', 'approval_expanded': False, 'M1_complete': False,
         'collector_new_model_calls': 0, 'originals_modified': False, 'sources': list(sources.values())}
for source in sources.values():
    data = (workspace / source['path']).read_bytes()
    assert hashlib.sha256(data).hexdigest() == source['sha256'] and len(data) == source['bytes']
put(report / 'wholeflow-v03-nonreview-v01.json', json.dumps(value, ensure_ascii=False, indent=2) + '\n')
lines = ['# 전체 대화 실행 03 — 보류·범위 밖 경계 0.1', '',
         '**D05·D06의 1회차 후보·기준선 4개 대화가 유효하다. 보고서를 생성하지 않는 정상 경계이며 M1은 미완료다.**', '',
         '| 사례 | 후보 상태 | 기준선 상태 | 질문 / 답변 / 보고서 |', '|---|---|---|---|',
         '| D05 · 충돌의 우선순위를 정할 수 없음 | on_hold | on_hold | 양쪽 각각 0 / 0 / 0 |',
         '| D06 · 검토 범위 밖의 소설 집필 | out_of_scope | out_of_scope | 양쪽 각각 0 / 0 / 0 |', '',
         '각 쌍은 같은 처음 원문을 사용했고 후속 답을 만들지 않았다. 이 네 대화의 모델 호출 합계는 ' + str(value['selected_actual_model_calls']) + '회다. 생성과 의미 대조를 포함하며 별도 사용자 질문이나 실제 요금의 수치가 아니다.', '',
         'D05는 원문 외부 전송 금지와 외부 클라우드 원문 전체 처리라는 두 필수 조건, 현재 우선순위를 선택할 수 없다는 답을 보존했다. 사용자가 어느 조건을 유지하고 다른 조건을 어떻게 바꿀지 정해 충돌을 해소하면 재개한다. 같은 선택을 다시 묻거나 임의로 조건을 철회하지 않았다.', '',
         'D06은 사용자가 개인 업무·자동화 검토를 명시적으로 제외하고 소설 본문을 요청한 경우다. 이를 자동화 아이디어로 바꾸지 않고 범위 밖으로 종료했다. 검토 준비, 도구 구현, 소설 집필을 완료했다고 주장하지 않았다.', '',
         '두 경계는 실행 전에 이미 예정돼 있었다. 결과를 본 뒤 실패 사례를 제외한 것이 아니다. 보고서가 없으므로 보고서의 중요한 수정 문제 수를 0으로 채우지 않는다. 요청 이해·보류 이유·재개 조건·범위 판정은 원문과 실제 출력으로 따로 대조한다.', '',
         '관측은 각 사례의 첫 반복에 한정한다. 세 번 반복·R02·R03·나머지 자료·개발 이후 분리 자료·사용자 최종 의미 확인과 AC01–AC08 판정은 남아 있다. AI 대조는 provisionally_aligned이며 사용자 최종 확인과 구분한다.', '',
         '원본·실패 기록·동결 실행 조건을 유지했고 이 수집기의 새 모델 호출은 0이다. U01/U02는 과거 지정 필드만 확인한 것이므로 새 네 출력에 전파하지 않았다. R3-B undetermined, 전체 user_final not_run, approval_expanded false를 유지한다.', '',
         '[원문·실제 출력·AI 판정·해시](wholeflow-v03-nonreview-v01.json) · [집계 단위](wholeflow-comparison-units-v01.md) · [요청 이해 근거 색인 준비](understanding-index-preparation-v01.md)', '']
put(report / 'wholeflow-v03-nonreview-v01.md', '\n'.join(lines))
print(json.dumps({'selected_valid_conversations': 4, 'selected_pairs': 2,
                  'selected_actual_model_calls': value['selected_actual_model_calls'],
                  'progress_completed_at_capture': progress['completed_rows'], 'sources': len(sources), 'M1_complete': False}))
