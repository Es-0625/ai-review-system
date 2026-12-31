# Task 7의 최종 소스·근거 결합

이 문서는 FREEZE-v06의 구조를 설명한다. 검사 완료와 실제 비활성 준비는 별도 RESULT·PINS에 기록한다. 문서 자체는 검사 성공이나 실행 권한이 아니다. 이전 설명 v01·v02와 모든 원기록은 보존한다.

```mermaid
flowchart LR
  A[정적 코드·정책·생성 자료·실행 파일 선택·검사 계약] --> B[source-manifest]
  B --> C[고정 prepared-plan]
  C --> D[source-files 구성요소 목록]
  B --> E[동결 소스에 대한 원시 로컬 검사]
  C --> E
  D --> E
  E --> F[local-proof]
  R[선택 실행 파일의 로컬 바이트 읽기] --> G[별도 evidence-binding]
  F --> G
  B --> G
  C --> G
  D --> G
  G --> H[새 비활성 coordinates]
```

`source-manifest`, `prepared-plan`, `profile`, `source-files`의 네 descriptor는 경로·SHA-256·바이트 수로 고정한다. 최종 검사 계획에도 같은 네 앵커와 전체 소스 결합을 넣는다. 결과를 정적 `preparation-inputs`에 다시 넣지 않아 자기 지문을 요구하는 순환을 만들지 않는다. 좌표는 별도 evidence-binding을 고정하며 재검사도 같은 근거를 읽는다.

보호 파일 `policy/materials.mjs`는 기존 `source-files`와 `dependency-files`의 `final_wholeflow_closure=false`를 요구한다. 두 파일은 구성요소 목록으로 유지한다. 전체 결합은 별도 최종 manifest·profile 및 네 앵커를 모두 검사하는 준비 근거에서 판단한다. false 필드를 무시해 실행을 허용하는 우회가 아니다. 실행 권한은 false이고 환경·전송 사전검사와 모델 평가 권한은 별도 후속 단계다.

동결본은 소유 소스 88개, manifest 항목 626개, 앵커를 포함한 검사 결합 629개다. 외부 dependency 426개와 이 수치는 겹치므로 더하지 않는다. 계산된 import 16곳, 모듈 상대 URL 59곳(Worker 10곳 포함), 프로세스 선택 보조 코드 5곳, 보존된 프로세스 경계 10곳을 분류했다. 코드 대상은 지문·경로를 검사하고 import 연결을 따라 포함한다. URL의 디렉터리 기준 계산, 자원, Worker 코드를 구분한다. 기존 프로세스 경계는 사용 범위를 기록했으며 소스 발견을 위해 실행하지 않는다.

과거 채택·입력·정답·확인 자료는 기존 manifest와 reader의 정확한 하위 descriptor 검사에 연결한다. 과거 scoped-expectations 자원은 adoption-prerequisites 안의 원 descriptor와 checker의 지문 확인을 보존한다. 과거 합성 fixture 트리를 다시 포장하지 않는다. 소스 결합은 모든 문장·경로가 실행됐다는 커버리지 주장이 아니다.

기존 8역할 검사 계약을 그대로 호출한다. 같은 Node suite를 여러 역할에 연결해도 실행은 한 번으로 센다. Node stdout의 실패 영수증 JSON과 TAP를 구분하고 TAP 보기에 원시 stdout의 정확한 바이트 시작·끝 위치를 기록한다. 원본 로그는 바꾸지 않는다. Python unittest와 실제 cold CLI의 기대 종료 1은 별도 자료형으로 검사하며 TAP 성공으로 바꾸지 않는다.

Cold CLI의 출력 계약은 진입점별로 다르다. `evaluate` stdout의 실패 영수증 JSON 한 건은 stderr의 `execution_result` 및 관측에 보존된 실행 결과와 정확히 같아야 한다. `prepare-evaluation` stdout은 비어 있고 관측의 실행 결과는 null이다. 제품의 `actual_model_calls`·`planned_conversations`가 null인 경우 그대로 검사하며, 필드가 없는 준비 실패에 임의의 0을 추가하지 않는다. 누락·추가·변조된 출력과 null→0 치환을 거부한다.

감시 자료는 별도로 완결성을 확인한다. cold proof·각 행의 `call_counts_verified=true`와 proof·행·관측의 필수 모델·probe·인증 읽기·재시도 수 0을 요구한다. exit1, 소유 문맥 확인, 금지시도 없음, 복원 1회, 실제 grant 없음도 검증한다. 행의 evaluator 0은 evaluate의 실제 실패 영수증 0과 연결하고 준비 실패의 필드 부재와 구분한다. 필드 누락·비영 값·verified=false·서로 모순되는 관측을 허용하지 않는다.

기존 final-002 cold6 원자료를 읽는 집중 검사는 정상 6행과 메모리에서만 만든 변조 186개를 확인했다. 원파일을 바꾸거나 과거 cold 프로세스를 재실행하지 않았다. 이 검사는 최종 Node 검사 수나 실제 cold6 프로세스 수에 합산하지 않는다.

FREEZE-v04 final-002의 Node197/Python32/cold6은 해당 소스에서 통과했지만 실제 준비 v04는 cold stdout을 모두 0바이트로 가정한 검증기 오류로 차단됐다. 원출력·실패·이전 완료 검사는 보존한다. 출력 및 감시 계약 수정 후 FREEZE-v06의 새 최종 계획은 Node199/Python32/cold6이다. 이전 결과를 새 소스 검사로 재귀속하지 않으며 최종 완료 여부는 RESULT와 PINS에서 확인한다.

새 준비는 명시적인 새 소유 경로만 사용한다. probe와 evaluation 제어는 모두 pause·authorized=false로 생성하고 권한 원문·grant·환경 probe·모델 평가를 만들지 않는다. 선택된 실행 파일의 로컬 바이트를 읽는 것은 그 파일을 호출하는 환경·전송 검사가 아니다.

R3-B=undetermined, user_final=not_run, approval_expanded=false, M1_complete=false, closed_trial_resume=false, automatic_retries=0을 유지한다. 제품의 미확인 합계 null은 로컬 검사 감시 기록의 0으로 치환하지 않는다. 로컬 0은 해당 프로세스 범위이며 작업자·호스트 전체 사용량은 측정하지 않았다.
