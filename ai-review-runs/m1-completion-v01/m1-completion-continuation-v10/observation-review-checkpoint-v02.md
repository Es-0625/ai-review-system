# 관측 경로 품질 검토·추가 보완 중간 기록0.2

**M1 미완료. v02는 고정81/81 검사와 세 지적의 독립 명세 재검토를 통과했지만, 별도 코드 품질 검토에서 필수 보완2건을 확인했다. 새 v03에서 수정 중이며 통합·실제 평가로 진행하지 않았다.** [중간 기록0.1](observation-review-checkpoint-v01.md)은 당시 상태로 보존한다.

| 기록 | 실제 결과 | 해석 범위 |
|---|---|---|
| v01 고정 검사 | 47/47·종료0 | 당시 검사 통과. 이후 발견한 명세 누락3건의 부재까지 입증하지 않음 |
| v01 독립 명세 검토 | [FAIL, 필수 보완3건](observation-spec-review-v01.md) | 중간 질문 원검사, 마지막 단계 연결, 내부 의존 자료 재검사 누락 |
| v02 결함 재현 | 기존 v01 대상23건: 정상3 통과·차단 기대20 실패 | 원 결함 재현이며 수정본 통과로 집계하지 않음 |
| v02 집중 검사 | 50/50, 추가34건 중33 통과·가상 입력1 실패, 가상 입력 보완 뒤 단독1/1 | 각 원기록 보존. 최종81건에 더해 새 통과 수로 합산하지 않음 |
| v02 고정 전체 검사 | 기존47+새34=81/81·종료0·fail/skip/cancel/todo0 | 실행 전후 소스 불변. 실제 모델 평가 아님 |
| v02 독립 명세 재검토 | [PASS](observation-spec-review-v02.md) | 기존 반례10개와 최종 제어 시점 변이2개 차단·정상8개 유지. 세 기존 지적 해결 |
| v02 별도 코드 품질 검토 | [With fixes, Important2건](observation-quality-review-v01.md) | 아래 추가 누락이 남아 통합 준비 완료로 선언할 수 없음 |

v02의 실행 의존144개·검사 지원21개·정확한8개 관찰 루트의 지정 자료414개, 최종 스냅숏1,385개의 해시가 대조됐다. 원본336개와 동결 v01 기록1,033개도 보존됐다. 이 수치는 각각의 검사 집합이며 서로 겹칠 수 있으므로 모두 더해 고유 파일 수로 표시하지 않는다.

## 추가 보완 두 건

1. **필수 호출 기록의 완전성:** 최종 보고서 생성 기록을 제거하거나 호출·전송 횟수를 일관되게0으로 바꿔도 유효한 관측으로 인정되는 반례가 있었다. 후보의 첫 F01 호출 기록을 제거한 가상 실행에서도 다음 독립 사례 허용이 유지됐다. 실제 생성된 turn·review·route에 필요한 역할과 원 제품의 단일 호출 규약을 연결해 검사해야 한다. 실제 평가의 actual1/simulated0과 로컬 가상 실행의 actual0/simulated1을 구분한다. 존재하지 않는 N05·질문 연결 역할까지 요구하지 않으며 정상 보류·범위 밖은 유지한다.
2. **보고서 전체의 마지막 보존 확인:** 앞 행을 관찰한 뒤 다음 행을 기다리는 동안 앞 행의 근거가 바뀌어도, 보고서가 현재 valid·next=true를 반환했다. 모든 비동기 취합 뒤 전체 근거를 동기적으로 다시 확인하고 현재 판정·집계·저장 경계에 반영해야 한다. 원래 기록된 다음 사례 결정과 검증 참조, 이미 실행한 뒤 행은 보존한다.

두 반례는 원본 파일을 바꾸지 않는 메모리 내 읽기 변형으로 재현했다. 품질 검토의 원출력·정확한 해시는 검토 JSON (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v10/observation-quality-review-v01.json`)에 있다. 이 재현의 실제 평가 호출은0회다.

## 현재 작업과 재개 경계

새 보완 경로는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-quality-v03/`다. v02 소스·81개 통과·명세 PASS·품질 지적과 모든 이전 실패를 그대로 두고, 새 재현·회귀 증거를 만든다. v03의 최종 결과는 이 중간 기록 작성 시점에 미완료다. 완료 판정에는 새 동결 검사, 독립 명세 재검토, 별도 품질 재검토가 필요하다.

그 뒤 [scope 기대 사본](scope-expectation-plan-v01.md), [공통 근거 설명](evidence-direction-plan-v01.md), [실제 실행 경로 연결](wiring-context-audit-v02.md)과 [재개 조건](next-evaluation-conditions-v01.md)을 차례로 처리한다. 아직 새 기대표·프롬프트 연결·실제 평가를 완료한 것이 아니다.

D04·D09는 별도 원문 대조 자료 `prior-d04-d09-meaning-watch-v01.md`와 JSON으로 남겼다. 서로 다른 허용 첫 행동과 의미 확인 후보를 구분했으며 기존 판정·기대표를 변경하거나 새 필수 승인 과제로 추가하지 않았다.

종료한 실제 시험의156계획·유효21·무효1·미실행134·호출102·재시도0은 보존한다. 기존 시험을 재개하거나 옛 성공을 합치지 않는다. 새 평가용 실제 모델·인증 자료 읽기·환경 probe·prepare/execute는 아직 수행하지 않았다. GitHub 확인 커밋787a460은 세 확인·A안 계획까지의 공개이며 이번 구현·검토 기록 공개는 후속 실제 대조로 확인한다.

D10 한 필드·D11 한 근거 연결·A안 선택의 승인 범위는 그대로다. 과거 D11 R3-B=undetermined·전체 user_final=not_run·approval_expanded=false·M1_complete=false를 유지한다.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
