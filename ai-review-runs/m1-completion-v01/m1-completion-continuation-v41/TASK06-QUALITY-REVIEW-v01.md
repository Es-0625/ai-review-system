Task6 동결 후보 v03의 **QUALITY 판정은 NEEDS_REPAIR**다. 미해결 Critical은 0건, Important는 1건이다. 비동기 준비 결과 출력 중 들어온 정상 취소 신호가 성공으로 처리되고 활성 제어가 남는 Q-01을 독립 재현했다. 기존 SPEC v03 PASS와 I-01·I-02 해결 기록은 변경하지 않는다.

검토 대상은 `TASK06-PINS-v03.json`(SHA-256 `fae9adb636df36c666860e7141da7ee0f923ee605e97eeff7f789f25f9b13d5c`, 249369바이트)이다. 이 검토는 Task6의 로컬 준비·실행 보호 통합에 한정하며 실제 평가 권한, 의미 정확성, Task7 또는 M1 완료 판정이 아니다.

**Important Q-01 — 결과 출력 중 취소된 준비가 활성 상태로 성공 반환됨**

- 위치: `N/runtime/prepare-safe-evaluation.mjs:27`의 마지막 signal 검사와 `:30`의 completion callback. N은 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01`이다.
- 조건: exported API에 정상 `AbortSignal`을 전달한다. 준비가 활성화된 뒤 비동기 `publishResult`를 기다리는 동안 같은 controller를 abort하고 publisher는 정상 종료한다. 직접 CLI에 signal 인수나 우회 인수를 추가한 조건이 아니다.
- 원인: `completion`은 `await deps.publishResult(ready)` 뒤 signal을 다시 확인하지 않는다. 따라서 `protectControl`은 실패가 없다고 판단해 `retainOnSuccess=true`에 따라 복원을 건너뛴다.
- 영향: 준비 Promise가 아직 완료되지 않았을 때 취소했지만 호출자는 `passed_live_evaluation_readiness`와 `evaluation_authorized=true`를 받는다. live control도 `action=none`, `authorized=true`로 남는다. 이는 제공된 취소 신호를 성공 경계까지 처리하지 못한 것이며, 성공한 준비만 활성 상태를 유지한다는 보호 계약을 충족하지 못한다. 단, 이 재현은 실제 실행 권한이나 모델 호출을 만든 증거가 아니다.
- 필요한 수정: completion의 보호 경계 안에서 출력 await가 끝난 뒤 signal을 다시 검사하여 취소를 실패·복원 경로로 보내야 한다. 최초 취소 원인과 해당 단계, 후속 복원 실패를 기존 방식으로 보존해야 한다. 비동기 출력 중 abort되는 회귀와 취소 없는 성공 회귀를 함께 확인한다. 이미 기록한 출력이나 실패 증거는 덮어쓰지 않는다.

새 취소 재현 결과 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK06-QUALITY-CANCEL-PROOF-v01/result.json`)는 다음을 관찰했다.

| 조건 | API 결과 | 복원 횟수 | 반환 후 제어 |
| --- | --- | --- | --- |
| 작업 시작 전에 abort | 취소 원인이 보존된 거부 | 1 | pause / authorized=false, 원래 바이트와 동일 |
| 비동기 출력 중 abort 후 publisher 정상 종료 | 성공 반환, evaluation_authorized=true | 0 | none / authorized=true, 원래 바이트와 다름 |

두 번째 조건의 이벤트 순서는 synthetic-activation → publication-start → valid-signal-aborted → publication-resolved → api-resolved였다. 결과 파일 SHA-256은 `b5985799ccd2d9babf4a616a6669fd48d61507a0b50ddbe9d58c3c4d1d57ea73`, 5428바이트다. 실행 기록 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK06-QUALITY-CANCEL-PROOF-v01/execution.json`)의 exit 0은 결함 재현 조건의 성립을 뜻한다. stderr는 0바이트이며 제품 준비 성공 검사가 아니다.

새 재현은 no-model guard를 먼저 불러온 로컬 Node 프로세스 1개에서 수행했다. 평가기 호출은 0이고 forbidden_attempts는 빈 배열이다. 네트워크·자식 모델 프로세스·인증 파일 읽기는 guard가 차단한다. 모든 fixture는 C41의 새 QUALITY proof 아래에 있고 합성 표시가 있으며, 실제 probe/evaluation grant가 없다. 제품 CLI나 실제 준비·평가를 실행하지 않았다. 제품 source 80개는 실행 전후 동일했다. 이 2개 비교 조건을 기존 Node 56개·Python 32개·cold CLI 6개 또는 SPEC 4개에 더하지 않는다.

**확인한 품질상 강점과 범위**

복원 문맥 확보와 downstream 입력 검사를 분리한 구조는 유지된다. 소유 좌표·초기 제어·별도 snapshot·live target을 결합한 뒤 plan/source/readiness를 보호 경계 안에서 읽는다. I-01의 지연 import와 I-02의 writer·signal·listener 초기화 이동을 코드 및 기존 실제 cold CLI/독립 SPEC 증거에서 확인했다. 후속 기록 오류가 복원을 막지 않으며, listener를 등록한 만큼 정리하고 최초·복합 오류를 보존한다. 복원 바이트를 확인한 경우만 authorization을 false로 표시하고, 미확인은 null로 남긴다.

Node의 runtime 모듈 5개, 직접 진입점 3개, A에서 파생된 preparation/evaluation-binding/probe, Python 부모와 회귀 fixture·검사를 읽었다. 원본 A/C40와 최종 파생 diff, v02→v03의 8개 repair diff를 바이트에서 재계산해 일치함을 확인했다. 좁게 복사한 writeResult와 C40 순수 예외 경계의 출처도 유지된다. Python 부모는 명령·raw 로그·자식 시작·로그 닫기·결과·실패 기록·복원 오류를 분리하고, 자식 코드를 보존하며 재시도하지 않는다. 이번 검토에서는 Q-01 외의 Critical/Important 문제를 확정하지 않았다.

**새 저장 검증과 보존**

읽기 전용 검증 증거 v01 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK06-QUALITY-EVIDENCE-v01.json`)과 보충 증거 v02 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK06-QUALITY-EVIDENCE-v02.json`)를 함께 사용한다. v01은 source·증거 파일·보존·diff 등 6개 절을 완료했으나 검토 helper의 두 가지 자료 형식 가정으로 exit 1이었다. Python 원시 stderr의 CRLF를 정규식에서 처리하지 않은 점과, SPEC의 `verification_errors=[]`를 숫자 0으로 가정한 점이다. 이 실패 파일과 실행 기록은 보존했다. 새 v02 helper는 해당 두 절을 다시 읽어 정상 처리했고 exit 0·errors=[]였다. 제품 소스나 원시 증거를 수정한 것은 없다. v01/v02의 descriptor 수는 서로 겹치므로 합산하지 않는다.

- 현재 source 80개, 외부 pin 226개, 유한 phase manifest 569개를 확인했다. 이는 Task7의 최종 전체 의존성 폐쇄가 아니다. v02 대비 변경은 8개, 동일한 source는 72개다.
- 증거 index는 각각 v01 4814파일/8링크, v02 7169파일/12링크, v03 8963파일/16링크다. 링크는 target 문자열만 대조하고 따라가지 않았다. 중첩 그룹을 합산하지 않는다.
- 최초 before snapshot 355개와 현재 348개 동일 파일을 대조했다. 나머지 7개는 허용된 metadata 변경이다. 보호 4개 파일, C40 helper, 원본 snapshot 그룹을 대조했다.
- 원 26개 사례·156개 일정·answer ledger를 포함한 사례 객체 및 지정 정책 필드는 역사 계획과 동일하다. N의 합성 실행 fixture 19개에는 실제 grant가 없고 source·실제 실행·공개 대상에서 제외된다. 새 QUALITY fixture는 이 19개에 포함되지 않는다.
- 최종 원시 로그는 Node 56/56·exit 0·stderr 0바이트, Python 32/32·exit 0, cold CLI 보호 조건 6/6과 일치한다. Python은 subprocess.run mock으로 실제 자식이 0이다. cold CLI의 로컬 Node 6개는 각각 주입 오류로 exit 1이며 제품 평가 성공이 아니다. Node guard 2개는 같은 프로세스 범위가 겹치며 Python 1개와 cold observation 6개도 별도 범위다. 제품 receipt의 null 호출 수를 0으로 바꾸지 않았다.
- SPEC 최종 HANDOFF와 10121 descriptor-version 대조/오류 빈 배열, 기존 초기화 재현 4/4를 읽어 연결했다. 이 수는 QUALITY가 새로 실행한 제품 테스트 수가 아니다. 실제 파일 symlink 재현은 기존 EPERM으로 여전히 미검증이다.

제품 suite나 변경 없는 긴 Task5 suite를 다시 실행하지 않았다. 제품·원본·이전 검토·실패 기록은 읽기 전용으로 유지했고 새 QUALITY 파일만 만들었다. 손상된 원래 self-review 문서와 교정된 UTF-8 문서도 각각 보존된 핀으로 확인했다.

다음 단계는 Q-01 수정과 새 회귀 증거, 새 동결 후보의 SPEC/QUALITY 재검토 및 루트 저장 검증이다. 현재 `final_wholeflow_closure=false`는 예정된 Task7 차단이므로 Task6 결함으로 분류하지 않았다. `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, `closed_trial_resume=false`, `automatic_retries=0`, `actual_execution_authority=false`를 유지한다. 강제 종료·전원 상실·OOM·전역 runtime 교체의 보장은 이 판정에 포함하지 않는다.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
