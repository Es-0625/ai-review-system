# D07-U04 이후 전체156 재개 경로 감사 0.1

**읽기 전용 감사 결과다. 새 정책·연결·실제 전체156을 실행했다는 뜻이 아니다.**

정책 0.2의 고정 의미 평가를 확인한 뒤, 변경된 정책을 전체 흐름에 연결하고 아래 근거를 결합한다. 기존 M1 완료 기준을 추가하거나 넓히지 않는다. 감사 중 제품 수정·테스트·모델·프로브·Git 작업은 없었다.

기준 폴더 `R`은 `ai-review-implementations/m1-integration-v01/records/m1-v01`이다.

## 변경 연결

| 현재 경로 | 새 버전에서 연결할 대상 |
|---|---|
| `wholeflow-n05-meaning-proposal-v01/provider.mjs` | 공통 정책 0.2 |
| `wholeflow-baseline-meaning-proposal-v04/provider.mjs`, `contract.mjs` | 공통 정책 0.2. 생성 요청과 저장 reader가 같은 정책을 검사 |
| `wholeflow-baseline-workflow-proposal-v07/turn.mjs`, `monitored-turn.mjs`, `reply.mjs` | 새 baseline meaning과 그 turn·reader |
| `wholeflow-conversation-proposal-v04/conversations.mjs` | 새 N05 meaning·baseline meaning/workflow |
| `wholeflow-controller-proposal-v10/runner.mjs`, `inspection-worker.mjs`, `inspection-worker-entry.mjs` | 새 conversation과 새 runner. Worker가 옛 runner를 검사하지 않도록 일치 |
| `wholeflow-environment-proposal-v08/environment.mjs` | 새 controller inspection |
| `wholeflow-report-proposal-v05/report.mjs` | 공통 정책 0.2·새 baseline reader·새 controller validity |

최소 변경 대상은 12개 파일이다. F01 meaning 0.3·session 0.4, 생성 프롬프트, conversation 0.4의 schedule, controller 0.10의 preflight·stage-authorization, report 0.4의 expectations, accounting·dispatch·factory와 정식 core는 변경 없이 참조할 수 있다. 새 폴더 전체 복사를 이유로 변경 없는 파일까지 기능 변경으로 집계하지 않는다.

## 새 회귀와 재사용

기존 통합64 중 변경 경계의 파일별 검사는 baseline 16, conversations 8, controller/reporter 11, integration 7, inspection 8, environment 4, dependencies 1로 **55개**다. 같은 시나리오를 새 import에 연결해 한 번 고정 실행한다. 현재 coupling의 후보 7역할·기준선 5역할·사용자 일시정지 3개 시나리오도 새 conversation에서 한 번 확인한다. 변경 없는 F01 8개·C13 1개의 기존 근거는 보존한다. 이 55와 3은 이전 검사 개수의 재분류이며 새 기능·새 사용자 요구가 아니다.

8역할의 근거 결합은 다음과 같다.

| 역할 | 근거 |
|---|---|
| conversation·controller·inspection·environment | 새 변경 경계 회귀의 계획·요약·원시 TAP. 같은 한 실행을 네 독립 실행으로 합산하지 않음 |
| dispatch_coupling | 새 conversation에 연결한 세 시나리오의 실행 근거 |
| accounting | 기존 `wholeflow-conversation-audit-local-v03`, 12개 |
| dispatch | 기존 `wholeflow-dispatch-local-v01`, 10개 |
| dispatch_factory | 기존 `wholeflow-dispatch-connection-local-v01`, 6개 |

재사용 세 근거의 계획 소스 15개와 plan/stdout 해시는 현재 파일과 일치했다. 최초 상대 경로 대조의 기준 오류는 계획별 실제 기준으로 바로잡아 읽기 전용으로 재확인했다. 새 실행이나 검사 통과를 생성하지 않았다.

`inspectLocalChecks`는 정확히 8역할을 요구하고, 모든 최종 source_manifest 파일이 실제 통과한 검사 계획 해시에 결합되어야 한다. 새 해시를 과거 검사 계획에 사후 추가하지 않는다. 공개용 경로 치환본·요약본으로 원증명을 대신하지 않는다.

## 실제 의존 자료

기존 통합 0.2의 정적 runtime 목록 130개는 새 폐쇄를 계산할 출발점이며 최종 파일 수가 아니다. 실제 import·파일 읽기를 새 경로로 다시 따라간다. 특히 다음을 명시적으로 포함한다.

- F01 `vendor/basis/f01-rules-v07.json`: `64dd1ddb80190d77f60f9ee3a3daddcf1d2527b5cb467c352d6371d01283b566`.
- 실제 N05 plan의 `evaluation-manifest.json`, `prompts/shared-mandatory-rules.txt`, `prompts/shared-output-checks.txt`, `prompts/candidate-review.txt`.
- 공통 정책 `materials.mjs`가 실제로 읽는 원본 meaning 프롬프트·rubric·schema와 baseline contract/prompt. 생성된 materials 사본만 고정하지 않음.
- 현재 runtime 선택, 준비·실행 스크립트의 정확한 provenance. 검사 측 기대·raw 로그 전체를 runtime 자료로 넓게 수집하지 않음.

## 준비·실행 순서

기존 `prepare-question-scope-actual-v02.mjs`와 `execute-question-scope-actual-v02.mjs`는 D07 여섯 위치 및 옛 정책용이므로 그대로 실행하지 않는다. 새 버전에서 `wholeflow-input-contract-v02/summary.json`의 `input_contract_candidate`를 읽고 cases 26개·schedule 156개를 필터 없이 유지한다. 기존 R02 네 쌍 승인도 같은 descriptor로 유지한다.

새 source manifest·local proof·report contract·현재 권한·control을 결합한다. 권한 원문은 “1차목표까지 진행하자”다. `inspectExecutionAsync(args,{environmentRequired:false})`를 통과한 뒤, 명시 선택을 `verifyRuntimeSelection(selection)`으로 확인하고 정규 반환 경로를 사용한다. 오래된 `INSTALLED_RUNTIME`을 선택값으로 사용하지 않는다.

현재 설치 패키지 경로는 읽기 전용 확인에서 Codex 26.1212.4238.0이다. 기록된 CLI 선택은 `d07-runtime-observation-v01/selection.json`의 0.178.0-alpha.5다. 경로 존속 확인은 새 환경 증명과 다르다. 새 `prepareWholeflowEnvironment` 결과의 proof를 `runPairSchedule`에 연결하고, 새 `saveWholeflowReport`로 집계한다. 실제 환경 proof는 새 plan/source/local proof/permission/runtime에 모두 결합돼야 한다.

`inspectFormalCore`는 원래 core의 formal-plan-09/formal-run-09를 재검사한다. 현재 core·실행 조건·원근거가 일치하면 재사용하며, 이는 2,108개 테스트 재실행이나 새 의미 정책의 검증을 뜻하지 않는다.

`record_only`, deadline null, 자동 재시도 0, 첫 무효·확인 불가 뒤 나머지 `not_run`을 유지한다. 전체156 뒤 R01/R02/R03와 AC08의 원인별 중요한 수정 수는 실제 결과 분석으로 남는다. `D11 R3-B=undetermined`, 전체 `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`다.
