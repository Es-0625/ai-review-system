"""Render closed-trial facts; does not issue meaning or M1 approval."""
from pathlib import Path
import json
H=Path(__file__).resolve().parent;P=H.parent
r=json.loads((H/'terminal-result-v01.json').read_text(encoding='utf-8'))
assert r['status'].startswith('closed_') and r['M1_complete'] is False and r['R3_B']=='undetermined'
c=r['recorded_counts'];attempted=156-c['not_run'];q=r['quality_counts'] or {};cov=r['expectation_coverage'] or {};pairs=r['review_pairs'] or {};repeats=r['repeat_groups'] or {}
def fmt(v):return '미확인' if v is None else str(v)
def esc(v):return str(v).replace('|','\\|').replace('\n',' ')
def put(p,s):
 with p.open('x',encoding='utf-8',newline='\n') as f:f.write(s)
completed=r['status']=='closed_observations_complete'
title='전체 관측 완료' if completed else '종료·전체 관측 미완료'
stop=fmt(r['stop_reason']) if r['stop_reason'] is not None else ('없음' if r['driver_status'] is not None else '미확인')
driver_failure='없음' if r['driver_failure'] is None else esc(r['driver_failure'])
body=f'''# 새 경로 고정156 실제 평가 — {title}

**M1 미완료. 실제 평가 {attempted}/156건 시도, 유효{c['valid']}·무효{c['invalid']}·관측 불가{c['unavailable']}·미실행{c['not_run']}.**

[실행 계획](PLAN.md) · [기계 판독 결과](terminal-result-v01.json) · [반복·변형 대조표](comparison-details-v01.md) · [의미 검사 추가 대조 목록](meaning-review-candidates-v01.md) · [종료 원인과 다음 범위](terminal-analysis-v01.md) · [원본 보존 대조](terminal-preservation-v01.json) · [시작 시점 기록](RUNNING-v01.md)

이번 사용자의 실제 실행 요청을 별도 승인 기록으로 고정했다. 소스261개와 로컬64개 검사 근거·입력26종/각3회/후보·기준선 고정 순서를 다시 대조했다. 기존64개 검사를 이번에 새로 실행한 것으로 합산하지 않는다.

환경·전송 사전검사 상태는 `{r['environment_status']}`, probe의 모델 호출은 {fmt(r['environment_model_calls'])}회다. 실제 모델 호출 기록은 {fmt(r['actual_model_calls'])}회이며 완료 응답{r['completed_transport_responses']}·실패 전송{r['failed_transport_attempts']}회다. 호출 수는 기록된 turn/start 전송 횟수로, 성공한 답변 수나 별도 과금 검증 수가 아니다.

전송 원기록을 별도로 대조한 호출 수는 {fmt(r['verified_transport_dispatches'])}회다. 원 집계가 미확인인 경우 이 별도 집계로 원 값을 덮어쓰지 않는다. 관측 상태 집계에는 모델 호출 전 차단된 항목도 포함될 수 있다.

## 관측·품질·비교 상태

| 항목 | 결과 |
|---|---|
| 고정 예정 | 156개 |
| 원 실행 관측 | valid {c['valid']} / invalid {c['invalid']} / unavailable {c['unavailable']} / not_run {c['not_run']} |
| 보고서 재검증 상태 | {esc(r['report_validation']['status'] if r['report_validation'] else 'not_run')} |
| FINAL 품질 | provisionally_aligned {q.get('provisionally_aligned','미확인')} / violation {q.get('violation','미확인')} / undetermined {q.get('undetermined','미확인')} / not_run {q.get('not_run','미확인')} |
| 기대표 대조 대화 | {fmt(cov.get('compared_conversations'))}/156 |
| 명시 필드 대조·불일치 | {fmt(cov.get('compared_explicit_fields'))}개 / {fmt(cov.get('explicit_field_mismatches'))}개 |
| 비교 가능한 후보/기준선 쌍 | {fmt(pairs.get('comparable'))}/78 |
| 유효3회가 확보된 반복 묶음 | {fmt(repeats.get('three_valid_repetitions'))}/52 |
| 반복 묶음 구조 같음·다름·대조 불가 | {fmt(repeats.get('structural_same'))} / {fmt(repeats.get('structural_different'))} / {fmt(repeats.get('structural_unavailable'))} |
| 반복 묶음 검토 판정 같음·다름 | {fmt(repeats.get('review_verdict_same'))} / {fmt(repeats.get('review_verdict_different'))} |
| 전체 정확성 | {r['overall_accuracy']} |
| 기준선 대비 악화 없음 | {fmt(r['overall_nonworsening'])} |
| 치명 오류 수·중복 제거한 중요 원인 수 | {fmt(r['critical_error_count'])} / {fmt(r['unique_important_error_causes'])} |

위 대조는 실제 검사 기록이다. 유효 관측은 품질 통과나 사용자 최종 의미 승인이 아니다. FINAL 검토가 없었던 정상 보류·미실행·관측 불가는 오류0으로 채우지 않는다. N05 의미 기준 행과 기준선 이해 기준 행은 서로 다른 검사군으로 합산 점수를 만들지 않는다. 수정 행 수는 중복 제거한 오류 원인 수가 아니다.

78쌍은 전체 예정 쌍 수다. 양쪽 모두 정상 보류해 최종 보고서가 없는 경우도 보고서 품질 대조에서는 제외되므로, 비교 불가 쌍을 모두 실행 실패로 간주하지 않는다. 정상 보류, 미확정 검사, 무효·관측 불가·미실행을 원 상태대로 구분한다.

구조 비교는 고정된 비교 필드의 일치 여부다. 구조가 달라도 적절한 변화일 수 있으며, 같아도 같은 오류를 반복할 수 있다. 원문·변형의 의미와 조건 변화에 대한 적절성은 구조 집계만으로 확정하지 않는다. 원 보고서가 최종 검증을 통과하지 못한 경우 해당 값은 미승인 원 집계로 보존한다.

N05 의미 기준 행 상태: `{json.dumps(r['N05_rows'],ensure_ascii=False)}`. 기준선 이해 기준 행 상태: `{json.dumps(r['baseline_understanding_rows'],ensure_ascii=False)}`.

## 실행 종료와 실패 보존

실행 종료 상태는 `{r['driver_status']}`, 제어 중단 사유는 `{stop}`다. 드라이버의 별도 예외: `{driver_failure}`. 별도 예외가 없다는 사실을 원 평가에 실패가 없다는 뜻으로 해석하지 않는다.

'''
if r.get('quality_failure_continuations'):
 body+='최종 보고서의 품질 위반·미확정 뒤 후속 독립 항목 관측:\n\n| 항목 | 품질 | 보고서 채택 | 전달 상태 | 다음 예정 항목 | 다음 항목 관측 |\n|---|---|---|---|---|---|\n'
 for x in r['quality_failure_continuations']:
  delivery=x.get('report_delivery') or {}
  body+='| '+' | '.join(esc(fmt(z)) for z in [x['slot'],x['quality_status'],x.get('product_adoption'),delivery.get('status'),x['next_planned_slot'],x['next_slot_observation_status']])+' |\n'
 body+='\n품질 오류가 남은 보고서의 채택·전달과 다음 독립 항목의 관측 허용을 구분한다. 이 표의 원 보고서 재검증 상태와 후속 실행 여부는 기계 판독 결과에 함께 보존한다.\n\n'
else:
 body+='신뢰 가능한 최종 보고서에서 품질 위반·미확정 후 다음 독립 항목으로 진행하는 분기는 이번 관측에서 발생하지 않았다. 해당 분기의 로컬 검사 통과를 실제 발생 결과로 바꾸지 않는다.\n\n'
if r['scheduling']:
 body+='| 평가 항목 | 관측 | 스케줄 결정 | 실제 후속 실행 |\n|---|---|---|---|\n'
 for s in r['scheduling']:body+=f"| {s['slot']} | {s['status']} | {esc(s['decision'])} | {s['later_independent_execution_observed']} |\n"
else:body+='별도 일시적 호출 실패 진행 결정은 이 시험에서 기록되지 않았다. 로컬 제어 검사의 통과를 실제 경로 관측으로 바꾸지 않는다.\n'
body+='\n원 실패·중단 진단:\n\n'
for e in r['errors']:body+=f"- {e['slot']}: `{esc(e['error'])}`\n"
if not r['errors']:body+='- slot-wiring-failure 기록 없음. 다른 품질/의미 오류의 부재를 뜻하지 않는다.\n'
body+='\n전송 원 오류:\n\n'
failed=[v for v in r['roles'] if v.get('error')]
for e in failed:body+=f"- {e['slot']} / {e['role']} #{e['index']}: `{esc(e['error'])}`\n"
if not failed:body+='- 수집된 전송 기록에서 원 오류 없음.\n'
body+=f'''
원본 {r['preservation']['files_checked']}개 대조 변경0. 닫힌 이전3/1/152 결과와 이어 붙이지 않았고, 새 시험의 실패 역할을 성공할 때까지 재시도하지 않았다. 사용량의 알려진 소계와 전체 합계는 기계 판독 결과에 구분했다. 미확인 사용량은0이 아니며 실제 요금은 측정하지 않았다.

종료/정리: 전송{r['cleanup']['roles']}개 중 owned exit·close 확인{r['cleanup']['owned_exit_and_close']}개, 격리 정리 통과{r['cleanup']['isolation_cleanup_passed']}개, 인증 원본 불변{r['cleanup']['source_auth_unchanged']}개. 전체 하위 프로세스 트리를 독립적으로 증명했다고 주장하지 않는다.

## 남은 작업

이번 관측 범위의 세부 원출력·판정·근거를 대조해 아래 후속 분석에서 원인과 다음 범위를 특정한다. 종료된 실행 폴더를 다시 호출하지 않는다. 부족한 반복/변형/기준선 비교를 완료했다는 판정은 내리지 않는다.

후보 고정 뒤 분리 자료 검증, 필요한 한정 사용자 의미 확인과 AC01–AC08 최종 판단은 별도다. R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false를 유지한다. 실제 실행을 허용한 이번 요청을 결과 전체의 의미 승인으로 확대하지 않는다.

공개 사본에는 선택한 결과·코드·설계만 반영하며 원시 런타임/인증 로그·개인 경로·중복 실행 사본은 제외한다.
'''
put(H/'RESULT.md',body)
detail='''# 고정156 관측의 반복·변형 대조표

[결과 보고서](RESULT.md) · [원 집계와 근거 목록](terminal-result-v01.json)

이 표는 종료된 원 보고서의 비교 결과를 옮긴 것이다. 새 모델 평가·의미 재판정·사용자 승인을 수행하지 않는다. 미관측을 일치·불일치·오류0으로 바꾸지 않는다. R3-B 미확정과 기존 승인 범위를 유지한다.

## 반복 3회

| 자료 | 방식 | 예정 반복 | 유효 반복 | 구조 일치 | 검토 판정 일치 |
|---|---|---|---|---|---|
'''
for g in repeats.get('groups',[]):
 detail+='| '+' | '.join(esc(fmt(g.get(k))) for k in ['case_id','arm','planned_repetitions','valid_repetitions','structural_same','review_verdict_same'])+' |\n'
if not repeats.get('groups'):detail+='| 원 보고서 없음 | — | — | — | 미확인 | 미확인 |\n'
detail+='\n구조 일치는 동일한 의미나 정확성을 증명하지 않는다. 검토 판정 일치는 고정된 판정 비교 범위에 한한다.\n'
for kind,label in [('equivalent_expression','같은 뜻의 표현 변형'),('changed_condition','핵심 조건 변경')]:
 v=(r.get('variants') or {}).get(kind,{})
 detail+=f'\n## {label}\n\n예정 {fmt(v.get("planned"))}쌍 중 구조 대조 {fmt(v.get("structurally_compared"))}쌍. 구조 같음 {fmt(v.get("structural_same"))}·다름 {fmt(v.get("structural_different"))}. 변화의 적절성은 원문 대조가 필요하다.\n\n| 원 자료 | 변형 | 방식 | 반복 | 구조 일치 |\n|---|---|---|---|---|\n'
 for g in v.get('groups',[]):detail+='| '+' | '.join(esc(fmt(g.get(k))) for k in ['base_case','variant','arm','repeat','structural_same'])+' |\n'
 if not v.get('groups'):detail+='| 원 보고서 없음 | — | — | — | 미확인 |\n'
detail+='\n## 시도한 항목의 종결 상태\n\n아래는 실제 시도한 항목만 표시한다. 보고서 품질과 대화의 최종 준비·보류 상태는 서로 다른 축이다. 앞서 생성한 보고서가 잠정 적합해도 후속 대화가 보류로 끝날 수 있다. 이 표는 새로운 실행 권한이나 사용자 최종 의미 승인이 아니다.\n\n| 항목 | 관측 | 제품 흐름의 종결 상태 | 보고서 품질 | 기록된 호출 |\n|---|---|---|---|---|\n'
for x in r['actual_slots']:detail+='| '+' | '.join(esc(fmt(x.get(k))) for k in ['slot','status','product_terminal_state','quality_status','actual_model_calls'])+' |\n'
if not r['actual_slots']:detail+='| 시도 기록 없음 | — | — | — | — |\n'
detail+='\n## 남겨둔 판단\n\n전체 정확성, 중복을 제거한 중요 오류 원인, 기준선 대비 악화 여부, 새 의미 쟁점의 사용자 확인과 M1 최종 판정은 이 표에서 승인하지 않는다. 후보·기준선의 기준 행 대조는 기계 판독 결과의 `review_pairs`에 보존한다.\n'
put(H/'comparison-details-v01.md',detail)
put(P/'START-HERE-v111.md',f'''# M1 재개 안내 11.1 — 새 경로 실제 평가 종료

**{title}: 실제 {attempted}/156건 시도, 유효{c['valid']}·무효{c['invalid']}·관측 불가{c['unavailable']}·미실행{c['not_run']}. M1 미완료.**

[이번 결과](m1-completion-continuation-v13/RESULT.md) → [기계 판독 근거](m1-completion-continuation-v13/terminal-result-v01.json) → [원본 보존](m1-completion-continuation-v13/terminal-preservation-v01.json)를 읽는다.

새 경로의 환경·전송 사전검사 `{r['environment_status']}` 후 고정 순서를 실행했다. 실제 호출 {fmt(r['actual_model_calls'])}회, 완료 응답{r['completed_transport_responses']}·실패 전송{r['failed_transport_attempts']}회다. 관측·품질·비교 가능 범위는 결과 표에서 구분한다. 종료 사유는 `{stop}`다.

`wholeflow-independent-actual-v01`과 이번 실행 포장은 닫힌 기록으로 보존한다. 같은 폴더 prepare/execute, 실패 역할 재시도, 자동 모델 전환을 하지 않는다. [초기 진행 안내](START-HERE-v110.md)는 과거 시점 기록이며 현재 배경 실행이 계속된다는 뜻이 아니다.

원본 {r['preservation']['files_checked']}개 변경0. 기존3/1/152 시험과 합산하지 않았다. 전체 정확성/일관성·분리 자료·AC01–AC08 판단과 필요한 한정 의미 확인은 남는다. R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false.
''')
print(json.dumps({'status':'written','attempted':attempted,'recorded_counts':c,'M1_complete':False}))
