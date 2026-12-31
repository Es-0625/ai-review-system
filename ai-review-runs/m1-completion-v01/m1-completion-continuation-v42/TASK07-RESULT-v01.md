# Task 7 구현 결과

Task 7의 로컬 구현, 최종 소스에 대한 검사, 새 비활성 준비와 재검사를 완료했다. 독립 SPEC·QUALITY 최종 검토, 부모 검증, GitHub 반영은 부모 작업에 남아 있다. 이 결과는 실제 모델 평가나 M1 완료가 아니다.

수정 대상은 `wholeflow-meaning-boundary-v01`이다. 먼저 Task 6 최종 소스 80개와 관련 원본의 지문을 보존했고, 현재 소스는 88개다. 변경은 22개 파일이며 그중 추가 8개, 삭제 0개다. 원본 정책 4개와 C40 복원 helper의 바이트는 그대로 유지했다.

`entrypoint/build-local.mjs`는 새 소유 경로와 정확한 evidence-binding descriptor만 받아 비활성 준비를 만든다. 정적 코드·정책·runtime 선택 → manifest → 고정 plan·구성요소 목록 → 실제 원시 검사 → 별도 evidence-binding → 새 coordinates의 순서로 묶었다. 검사 결과를 다시 정적 입력에 넣는 지문 순환은 없다. 구조와 사용 범위는 [SOURCE-LAYERS-v03](TASK07-SOURCE-LAYERS-v03.md)에 기록했다.

최종 동결은 FREEZE-v06 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v42/TASK07-FREEZE-v06.json`), SHA `d5a553b40b9b1d60208971b899a2082ce575421df9e4e977b38dd7c7f86389f0`이다. manifest 626항목과 네 앵커를 포함한 검사 결합 629개를 정확히 고정한다. dependency 426개와 이 수치는 겹치므로 더하지 않는다. 계산된 import·Worker·모듈 상대 자원·프로세스 선택 보조 코드의 고정 범위를 선언했고, 과거 자료 트리는 원래 manifest 및 reader의 하위 descriptor 검사에 연결했다. 모델용 생성기가 checker/gold를 가져오지 않는 분리 조건을 유지했다.

원래 26 cases, 반복 3회, candidate/baseline 총 156 schedule과 답변 ledger 참조를 유지했다. 준비 계획 비교는 source·profile·wiring·checker의 명시된 결합 필드만 갱신하며, 나머지 필드의 정확한 비교를 유지한다. 정책·의미 판단 기준은 바꾸지 않았다.

| 최종 검증 | 결과 | 근거 |
|---|---|---|
| 고정된 Node suite 1회 | 199/199 PASS, exit 0; fail/cancelled/skipped/todo 0 | final-003-all (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v42/TASK07-final-003-all/result.json`) |
| Python unittest | 32/32 PASS, exit 0; fail/errors/skipped 0 | final-003-python (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v42/TASK07-final-003-python/result.json`) |
| 실제 guarded cold CLI | 6/6 보호 조건 통과; 제품 종료값은 모두 의도된 1 | cold-cli-final-003 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v42/TASK07-cold-cli-final-003/result.json`) |
| 실제 새 비활성 준비 | build-local exit 0 | actual-preparation-v06 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v42/TASK07-actual-preparation-v06/result.json`) |
| 별도 준비 재검사 | `passed_inactive_preparation`, exit 0 | inspect-ready-v06 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v42/TASK07-inspect-ready-v06/stdout.log`) |

최종 검사 계획과 소스 사본은 실행 전에 저장했다. 모두 `source_unchanged=true`이며 필수 guard 완결성을 확인했다. 같은 Node suite를 기존 8역할에 연결한 것은 8회 실행으로 세지 않는다. 집중 검사·과거 검사·실패 영수증·실제 cold 프로세스도 서로 합산하지 않는다.

Node 원시 stdout SHA는 `a0445db45d525e437d57d04c9a140281a470bf0f6ecfd572e578cbf5138a58d4`이며 57,998바이트다. 의도된 실패 영수증 JSON 16개를 검증하고, TAP 보기는 원본의 바이트 `[702, 57998)`를 그대로 잘라 결합했다. 원시 로그를 정규화하거나 재구성하지 않았다. stderr는 0바이트다. Python과 cold 출력은 각각 별도 자료형으로 검증한다.

Cold `evaluate`의 stdout 실패 영수증은 stderr의 실행 결과 및 관측 결과와 정확히 같아야 한다. `prepare-evaluation`의 stdout은 비어 있어야 한다. proof·행의 verified 값, proof·행·관측의 필수 모델/probe/인증 읽기/재시도 수, 복원·exit·evaluator 관측을 서로 대조한다. 필드 누락·비영 값·모순·추가 출력·null→0 치환을 거부하는 회귀를 포함했다.

최종 local-proof SHA는 `0b2da33ac0dc5029b8db60ecbd36a7d8e8f32cbd07d70df6ff99b4f0ec6149ef`(216,587바이트), evidence-binding SHA는 `15091b0c8eea68770db30d1214badb39ff9f8b6edfebe2e2b5e92dbc15d5b2b2`(2,056바이트)다. 선택된 실행 파일은 바이트와 지문만 읽었고 호출·환경 probe·인증 읽기를 하지 않았다.

새 준비는 `execution-runs/task07-ready-v06`에 만들었다. coordinates SHA는 `1031a974ed9a24829035705ba108e2252446b9940e91aa7f1c15cc198cb48624`(5,504바이트)다. 새 파일 9개를 기록했고 probe와 evaluation 제어는 모두 `pause`, `authorized=false`다. evaluation 제어와 보존된 원본 snapshot의 바이트가 같다. authorization/grant·environment·evaluation·bound·report는 생성하지 않았다. 실제 준비 프로세스 guard도 금지시도 없이 완료됐다.

이전 final-002의 Node197/Python32/cold6 통과와 실제 준비 v04 실패는 서로 구분해 보존한다. v04 준비는 cold stdout을 모두 빈 것으로 가정한 오류로 차단됐고 새 준비 경로를 만들지 않았다. FREEZE-v05의 새 final 실행은 시작하지 않았다. 수정 후 최종 근거는 FREEZE-v06과 final-003에만 연결한다. 중단된 final-001의 최종 counts와 호출 수는 미확인으로 유지하며 원기록의 상수 0을 관측된 0으로 사용하지 않는다. 전체 경과는 [FAILURES-v01](TASK07-FAILURES-v01.md)에 정리했다.

PRESERVATION-v04 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v42/TASK07-PRESERVATION-v04.json`)는 원본 external 226개, 보호 4개, C40 helper, Task 6 snapshot 80개, 현재 소스 88개와 전체 결합 629개를 확인한다. 별도 원본 목록 33개와 범위를 정한 과거 보존 그룹도 확인했다. 겹치는 그룹 수를 더하지 않고, 과거의 방대한 fixture 트리를 재포장하거나 모두 새로 재해시했다고 주장하지 않는다. DIFFS-v04 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v42/TASK07-DIFFS-v04.json`)에 원본 대비 차이를 남겼다.

`R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, `closed_trial_resume=false`, `automatic_retries=0`을 유지한다. 관측된 모델/probe/인증 읽기 0은 완료된 로컬 검사·준비 프로세스 범위다. 작업자·호스트 전체 사용량은 측정하지 않았다. 제품 미확인 합계 null은 그대로이고, 자연어 의미 정확도·독립 일관성·실제 환경 준비·사용자 최종 승인·M1 완성은 검증하지 않았다. 이전 물리적 symlink 재현의 EPERM/미확인 제한도 그대로 남는다.

최종 파일·원시 근거·실패 기록·최신 실제 사용 보조 코드 목록은 PINS에서 정확한 지문으로 연결한다. 이 구현자 결과와 자체 점검은 독립 검토의 승인을 대신하지 않는다.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
