from pathlib import Path
import hashlib
import json

here = Path(__file__).resolve().parent
report = here.parent
workspace = report.parents[1]
root = workspace / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-actual-v03/execution'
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
for path in sorted((root / 'records').glob('*slot-validation.json')):
    value = json.loads(path.read_text('utf-8'))
    if value['slot']['slot_id'] in ['D02-R1-candidate', 'D02-R1-baseline']:
        assert value['slot']['arm'] not in selected
        selected[value['slot']['arm']] = read(path)
assert set(selected) == {'candidate', 'baseline'}
arms = {}
for arm, validation in selected.items():
    assert validation['validity']['status'] == 'valid'
    assert validation['validity']['audit']['status'] == 'passed'
    conversation = bound(validation['conversation'])
    assert conversation['status'] == 'completed' and conversation['protocol_error'] is None
    assert conversation['supplied_answer_ids'] == ['A01', 'A02', 'A03', 'A04']
    assert len(conversation['turns']) == 5 and len(conversation['routes']) == 4
    assert conversation['user_final'] == 'not_run' and conversation['approval_expanded'] is False
    turns = []
    for turn in conversation['turns']:
        outcome = bound(turn['outcome_ref'])
        if arm == 'candidate':
            raw = bound(outcome['artifacts']['output'])
            assert raw == outcome['output']
            ai = outcome['report']['review_status']['ai']['status']
            assert outcome['report']['review_status']['user_final']['status'] == 'not_run'
            meaning = bound(outcome['report']['review_status']['ai']['response_record'])
            state = raw['decision']['status']
            c03 = next(c['result'] for c in raw['completion'] if c['id'] == 'F01-C03')
        else:
            raw = bound(outcome['raw_output_ref'])
            ai = outcome['semantic_review']['ai_status']
            meaning = bound(outcome['semantic_review']['artifact'])
            state = raw['status']
            c03 = None
        turns.append({'checkpoint_ids': turn['checkpoint_ids'], 'state': state, 'f01_c03': c03,
                      'question_items': [{'id': q['id'], 'text': q['text']} for q in raw['questions']],
                      'ai_meaning': ai, 'user_final': 'not_run'})
    if arm == 'candidate':
        connection = bound(conversation['reviews'][0]['artifact'])
        run = bound(connection['run']['artifact'])
        raw = bound(run['provenance']['raw_model_output'])
        ai = run['semantic_review']['ai']['status']
        meaning = read(root / 'D02-R1-candidate/transports/role-0016-n05_meaning/output.raw.json')
        m07 = meaning['m07_assessment']
    else:
        raw = bound(outcome['raw_output_ref'])
        meaning = read(root / 'D02-R1-baseline/transports/role-0014-baseline_meaning/output.raw.json')
        m07 = meaning['review']['m07_assessment']
    review = raw['review']
    arms[arm] = {'validity': 'valid', 'initial_sources_sha256': conversation['initial_sources_sha256'],
                 'actual_model_calls': validation['validity']['audit']['actual_model_calls'],
                 'turns': turns, 'generation_turns': len(turns), 'answer_rounds': len(conversation['routes']),
                 'question_item_count': sum(len(x['question_items']) for x in turns),
                 'supplied_answer_ids': conversation['supplied_answer_ids'],
                 'classification': {k: review['classification'][k] for k in ['type', 'stage', 'purpose']},
                 'disposition': review['proposed_disposition']['value'],
                 'verification_task_count': len(review['verification_tasks']),
                 'request_coverage_all_addressed': all(x['status'] == 'addressed' for x in review['request_coverage']),
                 'first_action': {k: review['next_actions'][0][k] for k in ['kind', 'action', 'purpose']},
                 'm07_observed_target': m07['observed_target'],
                 'm07_checks': [{'check_id': x['check_id'], 'status': x['status']} for x in m07['checks']],
                 'future_comparison': m07['future_comparison'], 'ai_meaning': ai, 'user_final': 'not_run'}
assert len({a['initial_sources_sha256'] for a in arms.values()}) == 1
assert arms['candidate']['question_item_count'] == 5 and arms['baseline']['question_item_count'] == 4
assert [t['f01_c03'] for t in arms['candidate']['turns']] == ['not_met'] * 4 + ['met']
assert [t['state'] for t in arms['candidate']['turns']] == ['clarifying'] * 4 + ['ready_for_review']
assert [t['state'] for t in arms['baseline']['turns']] == ['clarifying'] * 4 + ['review']
last_route = read(root / 'D02-R1-candidate/transports/role-0012-answer_routing/output.raw.json')
assert [(x['question_id'], x['answer_ids']) for x in last_route['assignments']] == [('Q004', ['A04']), ('Q005', ['A04'])]
value = {'schema_version': 'M1-WHOLEFLOW-D02-PAIR-0.1', 'scope': 'D02 repeat 1 only',
         'same_initial_sources': True, 'same_ordered_answers': True,
         'candidate_last_two_questions_share_one_answer': True, 'arms': arms,
         'root_ai_comparison': 'Both preserve the ordered decisions and current review-only scope. Candidate prepares expected classification candidates and reasons; baseline observes a manual classification decision. Both leave actual automation effectiveness unproven and propose a bounded local next validation. Different next actions and task counts alone do not establish a material omission.',
         'repeat_consistency': 'not_yet_established', 'new_model_calls_by_collector': 0,
         'originals_modified': False, 'user_final': 'not_run', 'approval_expanded': False,
         'R3_B': 'undetermined', 'M1_complete': False, 'sources': list(sources.values())}
for source in sources.values():
    data = (workspace / source['path']).read_bytes()
    assert hashlib.sha256(data).hexdigest() == source['sha256'] and len(data) == source['bytes']
put(report / 'wholeflow-v03-d02-pair-v01.json', json.dumps(value, ensure_ascii=False, indent=2) + '\n')
candidate, baseline = arms['candidate'], arms['baseline']
text = f'''# 전체 대화 실행 03 — D02 첫 연속 대화 비교 0.1

**D02 1회차 후보·기준선이 모두 유효하다. M1은 미완료이며 세 번 반복의 일관성이나 사용자 최종 확인을 뜻하지 않는다.**

| 항목 | 후보 | 기준선 |
|---|---|---|
| 처음 원문 | 같은 해시 | 같은 해시 |
| 질문 문항 | {candidate['question_item_count']}개 | {baseline['question_item_count']}개 |
| 답변 전달 회차 | 4회 | 4회 |
| 응답 생성 회차 | 5회 | 5회 |
| 실제 모델 호출 | {candidate['actual_model_calls']}회 | {baseline['actual_model_calls']}회 |
| 최종 분류 | automation_proposal / idea | automation_proposal / idea |
| 다음 판단 | proceed_to_validation | proceed_to_validation |
| 별도 확인 과제 | {candidate['verification_task_count']}개 | {baseline['verification_task_count']}개 |
| AI 의미 대조 / 사용자 최종 확인 | 잠정 일치 / not_run | 잠정 일치 / not_run |

두 대화 모두 업무 → 입력 종류 → 처리 범위 → 산출물·완료 기준 순서로 진행했다. 후보는 마지막 회차의 산출물과 완료 기준을 두 문항으로 나눴지만, A04 한 답변을 Q004·Q005에 연결했다. 추가 답변을 요구하지 않았으며 세 질문이나 두 호출에서 종료하지 않았다.

후보의 C03은 앞 네 응답에서 not_met, 산출물과 필수 내용이 명시된 마지막 답변 후 met로 바뀌었다. 마지막 응답에서만 ready_for_review로 전환했고 이후 N05 보고서가 생성·검사됐다. 기준선도 같은 네 답변 뒤 review로 전환했다. 질문 문항 수 차이를 그대로 피로도 차이나 품질 우열로 환산하지 않는다.

원문과 실제 보고서를 읽은 현재 AI의 대조에서, 양쪽 모두 직접 쓴 한국어 회의 메모·PC 내부 처리·분류 후보만 제안·원문 수정/삭제 및 외부 전송 금지·이번 구현/설치/외부 조사 제외를 보존했다. 문제점·근거·미확인 사항·다음 검증을 연결했다.

첫 행동의 세부 방식은 다르다. 후보는 기대 후보와 본문 단서·선택/보류 이유를 먼저 적는 준비를, 기준선은 후보가 실제 정리 판단에 쓰일지 살피는 수작업 관찰을 제안했다. AI 대조의 대상 분류도 각각 expected_value_preparation과 workflow_observation이다. 후보의 미래 비교는 optional / not_recognized / not_explicit, 기준선은 not_applicable로 표시됐다. 실제 문장이 다른 두 결과를 같은 원출력의 판단 편차로 세지 않는다. 둘 다 자동화 실행이나 효과 측정을 마쳤다고 주장하지 않는다.

후보의 별도 과제는 0개지만 본문의 FND-0006과 한계에 분류 기준·메모 사례·실제 효과의 미확인이 남아 있고 ACT-0001과 연결된다. 기준선의 두 과제는 사례의 쓸모 확인과 향후 도구 조건 확인이다. 개수만으로 중요한 누락을 확정하지 않으며, 반복 결과와 원인별 의미 대조는 별도로 남는다.

사용자의 U01·U02 확인은 지정 과거 원출력에만 적용한다. 이 새 두 출력의 M07 필드나 전체 결과를 사용자 승인으로 바꾸지 않았다. R3-B undetermined, 전체 user_final not_run, approval_expanded false를 유지한다. 원출력과 검사 기록은 변경하지 않았고 이 수집기의 새 모델 호출은 0이다.

[단계별 질문·판정·원근거](wholeflow-v03-d02-pair-v01.json) · [비교 집계 단위](wholeflow-comparison-units-v01.md) · [한정 사용자 확인](s08-user-confirmation-v01.md)
'''
put(report / 'wholeflow-v03-d02-pair-v01.md', text)
print(json.dumps({'case': 'D02', 'repeat': 1, 'valid_conversations': 2,
                  'model_calls': {k: a['actual_model_calls'] for k, a in arms.items()},
                  'question_items': {k: a['question_item_count'] for k, a in arms.items()},
                  'sources': len(sources), 'M1_complete': False}))
