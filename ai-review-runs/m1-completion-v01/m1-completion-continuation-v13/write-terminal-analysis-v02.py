"""Write a source-bound explanation of the closed trial, without new approval."""
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime
import json

H=Path(__file__).resolve().parent
r=json.loads((H/'terminal-result-v01.json').read_text(encoding='utf-8'))
e=json.loads((H/'d15-routing-evidence-v01.json').read_text(encoding='utf-8'))
f=json.loads((H/'independent-fixed156-v01/freeze.json').read_text(encoding='utf-8'))
assert r['recorded_counts']=={'valid':29,'invalid':1,'unavailable':0,'not_run':126}
assert r['quality_counts']=={'provisionally_aligned':21,'violation':0,'undetermined':0,'not_run':135}
assert {k:r['expectation_coverage'][k] for k in ['compared_conversations','compared_turns','compared_explicit_fields','explicit_field_mismatches']}=={'compared_conversations':29,'compared_turns':47,'compared_explicit_fields':159,'explicit_field_mismatches':0}
assert r['actual_model_calls']==r['completed_transport_responses']==138 and r['failed_transport_attempts']==0
assert r['N05_rows']=={'aligned':184} and r['baseline_understanding_rows']=={'aligned':88}
assert r['preservation']['files_checked']==2502 and r['preservation']['changed']==0
assert all(r['cleanup'][k]==138 for k in ['roles','owned_exit_and_close','isolation_cleanup_passed','source_auth_unchanged'])
assert r['report_validation']['status']=='passed' and r['report_integrity']['status']=='passed'
assert r['repeat_groups']['three_valid_repetitions']==0 and all(v['structurally_compared']==0 for v in r['variants'].values())
assert r['automatic_retries']==0 and r['whole_execution_deadline_ms'] is None and r['budget_mode']=='record_only'
assert not r['scheduling'] and not r['quality_failure_continuations']
a,b=e['cases']['candidate'],e['cases']['baseline']
assert b['turns'][-1]['model_status']=='clarifying'
actual={x['slot']:x for x in r['actual_slots']}
groups=defaultdict(list)
for s in f['schedule']:groups[(s['case_id'],s['repeat'])].append(s['slot_id'])
comparable={(x['case_id'],x['repeat']) for x in r['review_pairs']['comparisons']}
coverage=Counter()
for key,slots in groups.items():
    assert len(slots)==2
    xs=[actual.get(s) for s in slots]
    if key in comparable:coverage['comparable']+=1
    elif any(x and x['status']=='invalid' for x in xs):coverage['invalid_member']+=1
    elif any(x and x['status']=='unavailable' for x in xs):coverage['unavailable_member']+=1
    elif all(x and x['status']=='valid' and x['quality_status']=='not_run' for x in xs):coverage['valid_zero_report_pair']+=1
    elif any(x is None for x in xs):coverage['not_fully_observed']+=1
    else:coverage['other_noncomparable']+=1
assert dict(coverage)=={'comparable':10,'valid_zero_report_pair':4,'invalid_member':1,'not_fully_observed':63}
elapsed=(datetime.fromisoformat(r['stages']['execute']['finished_at'])-datetime.fromisoformat(r['stages']['execute']['started_at'])).total_seconds()
answer=b['eligible_answers'][0]['source']['lines'][0]['text']
event=next(x for x in b['already_available_sources'] if x['id']=='D15-EVENT-E01')['lines'][0]['text']
qa,qb=a['questions'][1]['text'],b['questions'][1]['text']
def esc(x):return str(x).replace('|','\\|').replace('\n',' ')
rows=''
for key,label in [('conversation_status','대화 종결'),('conversation_terminal_reason','종결 이유'),('routing_status','답변 연결 형식 검사'),('routing_semantic_status','답변 연결 의미 판정'),('can_connect','답변 연결 허용'),('supplied_answer_ids','실제 전달한 고정 답변 ID'),('original_evaluation_status','전체 대화 관측')]:
    rows+=f'| {label} | `{esc(a[key])}` | `{esc(b[key])}` |\n'
md=f'''# 새 경로 고정156 실제 평가의 종료 원인과 남은 작업

**M1 미완료. 30/156건 시도: 유효29·무효1·관측 불가0·미실행126.**

[결과 보고서](RESULT.md) · [D15 원문·판정 대조 근거](d15-routing-evidence-v01.json) · [전체 집계](terminal-result-v01.json) · [반복·변형·종결 상태 표](comparison-details-v01.md)

## 확인된 결과

환경·전송 사전검사는 통과했다. 고정 입력26종 × 3회 × 후보·기준선의 순서와 모델 경로를 변경하지 않고 실행했다. 30번째인 D15 R1 기준선에서 답변 연결의 의미가 미확정으로 남아 중단됐다. D16 R1 기준선의 모델 전송 폴더는 만들어지지 않았고, 이후126건은 미실행으로 보존했다.

실제 전송138회 모두 응답을 완료했다. 자동 재시도0, 실패 전송0이며, 동일 슬롯을 성공할 때까지 다시 호출하거나 자동으로 모델을 바꾸지 않았다. 실행 포장의 경과 시간은 원시 시각 차이로 약 {elapsed/3600:.2f}시간이다. 전체 실행 시간 상한은 `null`, 사용량 정책은 `record_only`였다. 이번 종료 조건은 `prior_slot_invalid`다.

원본2,502개를 대조해 변경0을 확인했다. 전송138개 모두 소유 프로세스의 exit·close, 격리 정리, 인증 원본 불변이 기록됐다. 전체 하위 프로세스 트리를 독립적으로 증명한 것은 아니다. 종료된 이전3/1/152 시험과 이번 결과를 합산하지 않았다. R3-B 미확정과 기존의 한정 승인 범위는 유지했다.

## D15의 원문과 질문 차이

아래 자료는 모두 고정된 **가상 평가 자료**다. 실제 사용자의 공유 대상이나 허용 범위를 추정한 것이 아니다. 원문·실제 출력은 해시와 함께 [대조 근거](d15-routing-evidence-v01.json)에 보존했다.

D15-EVENT-E01, 1행:

> {event}

양쪽에 동일하게 제공된 D15-ANSWER-A01, 1행:

> {answer}

후보의 Q002 원문:

> {qa}

기준선의 Q2 원문:

> {qb}

후보의 답변 연결 에이전트는 두 질문 모두 A01을 `direct`로 연결했다. 자료나 외부 전송 예외를 새로 정하지 않고, 결정할 수 없다는 답을 한 번 전달했다. 기준선에서는 Q1만 `direct`로 연결하고 Q2는 `unavailable`로 분류했다. Q2가 대상별 자료 범위, 기기 내 열람과 사본 전달의 구분까지 물었으나 A01에 그 구분이 명시돼 있지 않다는 것이 실제 판정 이유다.

| 항목 | 후보 | 기준선 |
|---|---|---|
{rows}
양쪽 모두 원 대화 포장에는 `on_hold`가 남았다. 후보는 A01을 받은 뒤 F01이 보류로 종결했다. 기준선은 답변 연결이 미확정이어서 A01 전달 전에 보류했다. 기준선의 마지막 모델 응답 자체는 `clarifying`였고, 종결 이유는 `routing_passed_undetermined`였다. 첫 검토 보고서가 있었던 사실도 보존하며, 이후의 새로운 최종 검토가 완료됐다고 바꾸지 않는다.

## 중단이 전파된 경로

```mermaid
flowchart TD
  A[기준선 Q2와 고정 A01] --> B[연결 출력 형식 검사 passed]
  B --> C[Q2 의미 연결 undetermined]
  C --> D[can_connect false · A01 전달 차단]
  D --> E[대화 포장 on_hold]
  E --> F[관측 재생 검사의 정상 종결 조건 미충족]
  F --> G[대화 관측 invalid]
  G --> H[prior_slot_invalid · 남은126건 not_run]
```

`conversation-integrity.mjs`의 96행은 마지막 기준선 상태가 `completed`, `on_hold`, `out_of_scope` 중 하나인 정상 종결과 그에 맞는 종결 이유를 요구한다. 실제 기준선은 `clarifying` 이후 연결 미확정으로 멈췄으므로 해당 재생 조건을 충족하지 못했다. 원 오류 메시지는 이 조건의 `ERR_ASSERTION`이다. 전체 실행기는 관측 `invalid`와 `next_independent_case.allowed=false`를 받아 `prior_slot_invalid`로 중단했다. 코드 위치와 원문은 근거 JSON의 `code_locations`에 보존했다.

현재의 독립 진행 예외는 신뢰 가능한 최종 보고서의 품질 위반·미확정과, 근거·정리·제어가 검증된 특정 일시적 전송 실패에 적용된다. 중간 질문·답변 연결의 미확정은 기존 전체 중단 범위에 남아 있다. 이번 실행 중 그 범위를 넓히거나 무효 결과를 유효로 고치지 않았다.

| 검사 층위 | 실제 상태 | 의미 |
|---|---|---|
| 모델 전송 | 138회 응답 완료 | 생성·검사 응답을 수신함 |
| 기준선 답변 연결의 형식 | passed | 정해진 출력 형식과 참조 검사 통과 |
| 기준선 답변 연결의 의미 | undetermined | Q2에 고정 답변을 연결할 수 있는지 확정되지 않음 |
| 기준선 대화 포장 | on_hold | 답변을 만들어 넣지 않고 보류함 |
| 해당 전체 대화의 관측 | invalid | 현재 관측 규약의 정상 종결·재생 조건을 충족하지 못함 |
| 전체 실행 드라이버 | unavailable | 156건 전체 관측을 완료하지 못한 실행 상태 |
| 종료 보고서 재검증 | passed | 원 기록과 집계·제어 결과가 맞음. 의미 정확성 승인이 아님 |

원문과 고정 답변의 의미 연결이 실제로 잘못됐다고 이번 보고서에서 확정하지 않는다. 후보의 질문에도 자료 범위를 묻는 요소가 있으며, 기준선은 더 구체적인 구분을 요구한다. 질문 표현·세분화의 차이와 ‘결정할 수 없음’이라는 답의 적용 범위가 함께 영향을 줄 수 있다. **질문만의 오류, 답변 연결 에이전트만의 오류, 자료 부족 중 하나로 단정할 근거는 아직 부족하다.**

## 일관성·정확성의 확인 범위

| 항목 | 관측 결과 | 남는 한계 |
|---|---|---|
| 유효 대화의 고정 기대 필드 | 29건·47개 턴·159개 필드, 불일치0 | 모든 자연어 의미나 전체156건의 정확성 검증은 아님 |
| 유효 대화의 보고서 품질 | 잠정 적합21건, 보고서 없음8건 | 무효1건·미실행126건을 품질 통과로 세지 않음 |
| 원 보고서의 quality not_run | 135건 = 정상 보고서 없음8 + 무효1 + 미실행126 | ‘실제 대화 미실행135건’이라는 뜻은 아님 |
| 후보·기준선 보고서 비교 | 10/78쌍 | 정상 무보고서4쌍, 무효 포함1쌍, 관측 미완료63쌍은 제외 |
| 3회 반복 | 충분한 반복0/52묶음 | 동일·상이 판정을 하지 않음 |
| 같은 뜻의 표현 변형 | 비교0/24쌍 | 입력 동등성의 기존 확인을 출력 동등성 승인으로 확대하지 않음 |
| 핵심 조건 변경 | 비교0/24쌍 | 변화의 적절성은 미검증 |
| 실패 뒤 다음 독립 항목 진행 분기 | 실제 적용0건 | 로컬 검사 통과와 실제 분기 관측을 구분 |

유효 최종 검토의 N05 의미 기준행184개와 기준선 이해 기준행88개는 AI `aligned`로 기록됐다. 서로 다른 기준군을 합산 점수로 만들지 않는다. [의미 검사 색인](meaning-review-candidates-v01.md)은 `_meaning` 역할의 중간·최종·하위 검사행을 읽으므로 이 모집단과 다르며, 여기의 추가 대조 후보0개가 답변 연결까지 정확하다는 뜻은 아니다. D15의 `answer_routing` 미확정은 이 문서에 따로 보존했다.

기존 로컬64개 검사 근거는 이번 사전검사에서 원본과 연결을 다시 확인했으며,64개를 새로 실행한 것으로 합산하지 않는다. 환경·전송 통과, 보고서 재검증 통과, AI 잠정 의미 판정, 사용자 최종 의미 승인은 서로 다른 상태다.

## 남은 작업과 재개 조건

1. **D15의 답변 연결 기준을 먼저 정한다.** 복합 질문 중 일부에 대한 ‘결정 불가’ 답을 어떻게 연결할지, 답한 부분과 미답 부분을 어떻게 표시할지 명시한다. 질문을 무조건 짧게 만들거나 A01을 모든 세부 항목의 답으로 확장하지 않는다. 원문·출력·원판정은 유지하고 변경안에서만 다룬다.
2. **독립 평가 지속 범위를 별도로 정한다.** 안전하게 보류된 중간 연결 미확정을 미완료 관측으로 보존하고 다음 독립 항목을 허용할지 검토한다. 허용하더라도 같은 대화 재개·답변 생성·제품 준비 승인은 허용하지 않는다. 근거 누락·전송 불확실·실제 사용자 중단 등의 기존 차단 조건과 구분한다. 이는 현재 고정 제어 규칙의 변경이므로 이번 실행에 소급 적용하지 않는다.
3. **진단 문구와 로컬 경계를 보완한다.** 일반 assert 메시지와 함께 Q2, `routing_passed_undetermined`, 답변 미전달, 원 종결 상태, 중단 정책을 연결한다. 형식 정상·의미 미확정, 부분 답변, 결정 불가, 강제 답변 연결 금지, 독립 진행 허용·차단의 양쪽을 검사한다.
4. **그다음 실행 계획을 고정한다.** 이번 폴더는 닫힌 기록이다. 남은126건을 몰래 이어 실행하거나 원 실패를 재호출하지 않는다. 필요한 실행 범위와 이전 결과의 사용 범위를 먼저 정하고, 새 규칙·새 폴더·새 계획에서 수행한다. 서로 다른 조건의 결과를 하나의 고정156 시험으로 합산하지 않는다.

현재 M1의 AC07 반복·변형 검증과 AC08 전체 기준선 비교·중요 오류 원인 판단은 미완료다. 전체 정확성, 중복 제거한 중요 오류 원인 수, 기준선 대비 악화 여부는 미확인으로 남긴다. 후보 고정 뒤 분리 자료 검증과 필요한 한정 사용자 의미 확인도 후속 범위다. **R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false**를 유지한다. 이번 실제 실행 요청을 새 의미 승인으로 확대하지 않는다.

보고서 작성 보조기 v01은 원 상태명을 `clarify`로 가정해 문서 생성 전에 실패했다. 원기록의 `clarifying`를 확인한 뒤 별도 v02에서 해당 표기만 바로잡고 검사를 다시 수행했다. [보조기 실패 기록](report-helper-failure-v01.json)과 실패한 v01 코드는 보존했다. 이는 결과 문서 작성기의 실패이며, 실제 모델 재평가나 원 실험 판정 변경이 아니다.

후속 구현·추가 모델 평가·156건 재호출은 이번 작업에서 수행하지 않았다. 공개 사본에는 결과·대조 근거·분석 코드만 선별하고, 원시 전송·인증 로그·중복 실행 사본·개인 경로는 제외한다.
'''
with (H/'terminal-analysis-v01.md').open('x',encoding='utf-8',newline='\n') as s:s.write(md)
with (H/'analysis-check-v01.json').open('x',encoding='utf-8',newline='\n') as s:
    json.dump({'status':'passed','report_helper_version':'0.2','prior_helper_failure_record':'report-helper-failure-v01.json','pair_exclusions':dict(coverage),'pair_denominator':len(groups),'executed_seconds':elapsed,'case_counts':r['recorded_counts'],'expectation_fields':159,'new_model_calls':0,'new_meaning_approval':False},s,ensure_ascii=False,indent=2);s.write('\n')
print(json.dumps({'status':'written','pair_exclusions':dict(coverage),'elapsed_seconds':elapsed,'new_model_calls':0}))
