from pathlib import Path
import collections
import hashlib
import json

here = Path(__file__).resolve().parent
report = here.parent
workspace = report.parents[1]
root = workspace / 'ai-review-implementations/m1-integration-v01/records/m1-v01'
sources = []


def read(path):
    data = path.read_bytes()
    sources.append({'path': path.relative_to(workspace).as_posix(),
                    'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)})
    return json.loads(data)


def put(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(value)


plan = read(root / 'wholeflow-input-contract-v02/records/000002-input-contract-candidate.json')
assert plan['preparation_only'] is True and plan['execution_authority'] is False
assert plan['repetitions'] == 3 and len(plan['cases']) == 26 and len(plan['schedule']) == 156
rows = []
for entry in plan['cases']:
    path = Path(entry['data']['record_ref'])
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == entry['data']['sha256']
    assert len(data) == entry['data']['bytes']
    case = read(path)
    checkpoints = case['provenance']['original_checkpoints']
    assert {c['checkpoint_id'] for c in checkpoints} == {c['id'] for c in case['schedule']['checkpoints']}
    report_points = [c['checkpoint_id'] for c in checkpoints if c['decision'] == 'ready_for_review']
    slots = [s for s in plan['schedule'] if s['case_id'] == entry['case_id']]
    assert len(slots) == 6
    assert collections.Counter(s['arm'] for s in slots) == {'candidate': 3, 'baseline': 3}
    rows.append({'case_id': entry['case_id'], 'kind': entry['kind'],
                 'expected_states': [{'checkpoint_id': c['checkpoint_id'], 'state': c['decision']}
                                     for c in checkpoints],
                 'expected_report_checkpoints': report_points,
                 'expected_terminal_state': checkpoints[-1]['decision'],
                 'planned_conversations': 6,
                 'planned_case_repeat_pairs': 3,
                 'expected_report_checkpoint_pairs': 3 * len(report_points)})

with_reports = [x for x in rows if x['expected_report_checkpoints']]
without_reports = [x for x in rows if not x['expected_report_checkpoints']]
assert [x['case_id'] for x in without_reports] == ['D05', 'D06', 'D10', 'D13', 'P03']
assert len(with_reports) == 21
assert sum(x['expected_report_checkpoint_pairs'] for x in rows) == 66
value = {'schema_version': 'M1-WHOLEFLOW-COMPARISON-UNITS-0.1',
         'basis': 'Frozen pre-execution development expectations, not observed results or user approval',
         'planned_conversations': 156, 'planned_repeat_groups': 52,
         'planned_case_repeat_pairs': 78,
         'expected_pairs_with_one_or_more_report_checkpoints': 63,
         'expected_pairs_without_report_checkpoints': 15,
         'expected_report_checkpoint_pairs': 66,
         'cases': rows, 'sources': sources,
         'frozen_plan_or_evaluator_modified': False,
         'actual_results_adjudicated': False, 'new_model_calls': 0,
         'user_final': 'not_run', 'approval_expanded': False,
         'R3_B': 'undetermined', 'M1_complete': False}
for source in sources:
    data = (workspace / source['path']).read_bytes()
    assert hashlib.sha256(data).hexdigest() == source['sha256'] and len(data) == source['bytes']
put(report / 'wholeflow-comparison-units-v01.json', json.dumps(value, ensure_ascii=False, indent=2) + '\n')
put(report / 'wholeflow-comparison-units-v01.md', '''# 전체 대화 비교의 집계 단위 0.1

**기존 고정 자료의 사전 기대를 풀어 쓴 안내다. 실제 결과의 통과 판정이나 완료 기준 변경이 아니다. M1은 미완료다.**

| 집계 단위 | 고정 계획에서의 수 | 의미 |
|---|---:|---|
| 대화 실행 위치 | 156 | 26종 × 3회 × 후보·기준선 |
| 같은 자료·비교군의 반복 묶음 | 52 | 26종 × 2군. 보고서가 없는 정상 종료도 상태·조건 보존을 비교 |
| 사례·반복별 후보–기준선 쌍 | 78 | 26종 × 3회. 모두 보고서 생성이 정답인 것은 아님 |
| 보고서 시점이 있는 것으로 예정된 쌍 | 63 | 21종 × 3회. 실제 양쪽 결과의 유효성·시점 일치는 별도 확인 |
| 보고서 없는 종료가 예정된 쌍 | 15 | D05·D06·D10·D13·P03 × 3회 |
| 예정된 보고서 시점별 비교쌍 | 66 | 위 63쌍에 D14의 변경 후 시점 3개를 추가 |

D05·D10·D13·P03은 보류, D06은 범위 밖 종료가 사전 기대다. 실제로 이 상태가 적절했는지는 원문·응답을 대조해야 한다. 이 15쌍에 보고서가 없다는 이유만으로 실패로 세거나, 보고서의 중요한 수정 문제 수를 0으로 채우지 않는다. 반대로 보고서가 필요한 사례가 잘못 보류되었다면 관측 뒤에 분모에서 빼지 않는다.

D14는 처음 보고서와 목표 변경 후 보고서를 각각 비교한다. D15는 처음에는 보고서가 가능하지만 공유 범위 변경과 답변 후에는 보류가 기대된다. D15의 첫 보고서는 이전 시점의 비교 자료이며, 뒤의 보류를 무시하고 현재 사용 가능한 보고서로 재채택해서는 안 된다.

동결 보고기의 `comparable_review_rows`는 사례·반복 쌍 단위의 불리언이다. `all_review_pairs_comparable`가 false라는 사실만으로 전체 실행 실패라고 판단하지 않는다. 원래 보고서를 요구하지 않는 사례와 무효·미실행 때문에 비교할 수 없는 사례를 구분한다. 보고기 원값은 그대로 보존한다.

위 수는 개발 기대표의 집계다. 실제로 비교할 수 있었던 쌍 수·각 시점 결과·오류 수와 따로 보고하며, 사용자 의미 확인을 대신하지 않는다. 중요한 수정 문제 수는 기준 위반 행 수를 그대로 쓰지 않고 원문·출력 위치와 같은 원인을 대조한다.

현재 실행의 자료·프롬프트·검증기·일정은 수정하지 않았다. 새 모델 호출은 0이고 원근거 27파일의 해시를 재확인했다. U01·U02는 지정 과거 출력의 필드에 한정하며 R3-B 미확정, 전체 user_final not_run, approval_expanded false를 유지한다.

[사례별 상태·시점과 원근거](wholeflow-comparison-units-v01.json) · [AC01–AC08 최종 대조 기준](m1-final-adjudication-checklist-v01.md)
''')
print(json.dumps({k: value[k] for k in ['planned_conversations', 'planned_case_repeat_pairs',
                                      'expected_pairs_with_one_or_more_report_checkpoints',
                                      'expected_pairs_without_report_checkpoints',
                                      'expected_report_checkpoint_pairs', 'new_model_calls']}))
