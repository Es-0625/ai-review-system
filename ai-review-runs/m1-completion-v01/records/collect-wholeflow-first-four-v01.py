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
    data = path.read_bytes()
    sources[str(path)] = {'path': path.relative_to(workspace).as_posix(),
                          'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}
    return json.loads(data)


def bound(ref):
    path = Path(ref['record_ref'])
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == ref['sha256'] and len(data) == ref['bytes']
    return read(path)


def put(path, text):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(text)


selected = {}
for path in sorted((execution / 'records').glob('*slot-validation.json')):
    value = json.loads(path.read_text('utf-8'))
    slot = value['slot']
    if slot['case_id'] in ['D01', 'D02', 'D03', 'D04'] and slot['repeat'] == 1:
        assert slot['slot_id'] not in selected
        selected[slot['slot_id']] = read(path)
assert len(selected) == 8
rows = []
for slot_id, validation in selected.items():
    assert validation['validity']['status'] == 'valid' and validation['validity']['audit']['status'] == 'passed'
    conversation = bound(validation['conversation'])
    assert conversation['status'] == 'completed' and conversation['protocol_error'] is None
    assert conversation['user_final'] == 'not_run' and conversation['approval_expanded'] is False
    assert conversation['automatic_retries'] == 0
    arm = validation['slot']['arm']
    turns = []
    for turn in conversation['turns']:
        outcome = bound(turn['outcome_ref'])
        if arm == 'candidate':
            output = bound(outcome['artifacts']['output'])
            assert output == outcome['output']
            state = output['decision']['status']
            c03 = next(x['result'] for x in output['completion'] if x['id'] == 'F01-C03')
            ai = outcome['report']['review_status']['ai']['status']
        else:
            output = bound(outcome['raw_output_ref'])
            state = output['status']
            c03 = None
            ai = outcome['semantic_review']['ai_status']
        turns.append({'checkpoints': turn['checkpoint_ids'], 'state': state,
                      'question_items': len(output['questions']), 'f01_c03': c03, 'ai_meaning': ai})
    assert len(conversation['reviews']) == 1
    if arm == 'candidate':
        connection = bound(conversation['reviews'][0]['artifact'])
        run = bound(connection['run']['artifact'])
        output = bound(run['provenance']['raw_model_output'])
        ai = run['semantic_review']['ai']['status']
        assert run['semantic_review']['user_final']['status'] == 'not_run'
    review = output['review']
    rows.append({'slot_id': slot_id, 'case_id': validation['slot']['case_id'], 'arm': arm,
                 'status': 'valid', 'actual_model_calls': validation['validity']['audit']['actual_model_calls'],
                 'initial_sources_sha256': conversation['initial_sources_sha256'],
                 'question_items': sum(t['question_items'] for t in turns),
                 'question_rounds': sum(t['question_items'] > 0 for t in turns),
                 'answer_rounds': len(conversation['routes']), 'supplied_answer_ids': conversation['supplied_answer_ids'],
                 'turns': turns, 'classification': review['classification']['type'], 'stage': review['classification']['stage'],
                 'disposition': review['proposed_disposition']['value'],
                 'verification_tasks': [{'origin': t['origin'], 'inherited_task_id': t['inherited_task_id'],
                                         'blocks_next_validation': t['task_assessment']['blocks_next_validation']}
                                        for t in review['verification_tasks']],
                 'ai_meaning': ai, 'user_final': 'not_run'})
for case_id in ['D01', 'D02', 'D03', 'D04']:
    pair = [r for r in rows if r['case_id'] == case_id]
    assert len(pair) == 2 and len({r['initial_sources_sha256'] for r in pair}) == 1
    assert pair[0]['supplied_answer_ids'] == pair[1]['supplied_answer_ids']
assert sum(r['actual_model_calls'] for r in rows) == 54
progress = read(sorted((execution / 'records').glob('*progress.json'))[-1])
assert progress['completed_rows'] >= 8 and progress['total'] == 156
value = {'schema_version': 'M1-WHOLEFLOW-FIRST-FOUR-0.1', 'scope': 'D01-D04 repeat 1 only',
         'selected_valid_conversations': 8, 'selected_comparison_pairs': 4,
         'planned_conversations': 156, 'progress_completed_at_capture': progress['completed_rows'],
         'current_driver_terminal_at_capture': (root / 'driver-summary.json').exists(),
         'selected_actual_model_calls': 54, 'rows': rows,
         'originals_modified': False, 'collector_new_model_calls': 0,
         'repeated_consistency': 'not_yet_established', 'overall_accuracy': 'not_established',
         'user_final': 'not_run', 'approval_expanded': False, 'R3_B': 'undetermined', 'M1_complete': False,
         'sources': list(sources.values())}
for source in sources.values():
    data = (workspace / source['path']).read_bytes()
    assert hashlib.sha256(data).hexdigest() == source['sha256'] and len(data) == source['bytes']
put(report / 'wholeflow-v03-first-four-v01.json', json.dumps(value, ensure_ascii=False, indent=2) + '\n')
lines = ['# 전체 대화 실행 03 — 첫 네 사례 중간 결과 0.1', '',
         '**D01–D04의 1회차 후보·기준선 8개 대화가 유효하다. 전체 계획은 156개이며 M1은 미완료다.**', '',
         '| 사례 | 후보: 문항 / 답변 회차 / 모델 호출 | 기준선: 문항 / 답변 회차 / 모델 호출 |',
         '|---|---|---|']
for case_id in ['D01', 'D02', 'D03', 'D04']:
    pair = {r['arm']: r for r in rows if r['case_id'] == case_id}
    parts = [' / '.join(str(pair[a][k]) for k in ['question_items', 'answer_rounds', 'actual_model_calls'])
             for a in ['candidate', 'baseline']]
    lines.append('| ' + case_id + ' | ' + ' | '.join(parts) + ' |')
lines += ['', '이 표의 실제 모델 호출 합계는 **54회**다. 현재 실행 03의 선택한 8개 대화만 포함하며, 실행 01·02의 실패나 이전 S08 호출은 이 합계에 포함하지 않는다. 질문에 제공한 답은 고정된 가상 답변 원장에서 가져왔으며 실제 사용자 피로도를 측정한 결과가 아니다.', '',
          '각 쌍은 같은 처음 원문과 같은 순서의 답변을 사용했다. 양쪽 모두 automation_proposal / idea로 분류하고, 보고서에서는 proceed_to_validation을 제안했다. 이는 다음 검증을 제안하는 판단이며 구현·실제 효과 검증을 수행했다는 뜻이 아니다.', '',
          '## 원문과 출력에서 관측한 범위', '',
          '- D01: 메모 탐색을 돕는 목표와 로컬 처리·원문 보존 조건을 유지했다. 첫 비교의 자세한 차이는 별도 기록에 남겼다.',
          '- D02: 네 선행 선택을 순서대로 처리했다. 후보의 마지막 두 문항은 한 답변으로 해결했고, C03은 산출물과 내용상 완료 기준이 명시된 뒤에만 met로 바뀌었다.',
          '- D03: 30%는 희망치로 보존했다. 후보는 F01의 미확인·비차단 과제 1개를 인계했고, 기준선은 대응하는 과제를 새로 남겼다. 실제 효과 측정을 했다고 주장하지 않았다.',
          '- D04: 두 조건의 충돌을 보존해 우선순위를 질문했다. 후속 선택 뒤 클라우드 처리를 제외하고 해결 근거를 남겼다. 후보의 C03은 이미 명확한 보고서 기준으로서 유지했고, 충돌·사용자 선택 항목은 답변 후 충족으로 갱신했다.', '',
          '위 네 관측은 해당 원문과 실제 출력에 대한 AI 대조다. 전체 의미의 사용자 최종 확인이나 세 번 반복의 일관성 완료를 뜻하지 않는다. 서로 다른 첫 행동·과제 수만으로 우열이나 누락을 확정하지 않았으며, 기준 위반 행 수와 원인별 실제 수정 문제 수는 최종 대조에서 구분한다.', '',
          '## 남은 범위', '',
          '나머지 고정 대화·세 번 반복·R02 표현 변경·R03 조건 변경의 대조, 개발 이후 분리 자료, 필요한 사용자 의미 확인, AC01–AC08 최종 판정이 남아 있다. 실행 중이거나 대기 중인 위치를 오류 0건으로 채우지 않는다. 전체 실행이 끝나야 종료 수집기와 사용량 수집기를 실행한다.', '',
          '기존 실행 01·02의 실패와 모든 원출력을 보존했다. 동결 프롬프트·자료·검증기를 바꾸지 않았고, 이 수집기의 새 모델 호출은 0이다. U01/U02는 지정 과거 원출력 필드만 확인됐으며 이번 8개 출력의 승인으로 확대하지 않았다. R3-B undetermined, 전체 user_final not_run, approval_expanded false를 유지한다.', '',
          '[단계·호출·원근거 JSON](wholeflow-v03-first-four-v01.json) · [D02 상세 비교](wholeflow-v03-d02-pair-v01.md) · [집계 단위](wholeflow-comparison-units-v01.md) · [한정 사용자 확인](s08-user-confirmation-v01.md)', '']
put(report / 'wholeflow-v03-first-four-v01.md', '\n'.join(lines))
print(json.dumps({'valid_conversations': 8, 'comparison_pairs': 4, 'actual_model_calls': 54,
                  'progress_completed_at_capture': progress['completed_rows'], 'sources': len(sources), 'M1_complete': False}))
