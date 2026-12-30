# Task 7 구현 인계 초안

**M1 미완료 · 통합 준비 5/7 완료 · Task 6 품질 수정 중. 이 문서는 후속 인계 준비이며 Task 7 구현 시작이나 실제 실행 승인이 아니다.**

[기존 계획](PLAN-v01.md)의 Task 7과 [준비 근거 연결 참고](TASK07-READINESS-NOTE-v01.md)를 실행 가능한 작업 순서로 연결한다. Task 6의 새 명세·품질 검토 PASS와 부모의 저장 증거 확인·완료 기록을 받은 뒤에만 구현을 시작한다. 이 문서는 AC01–AC08의 완료 기준을 바꾸지 않는다.

작업 루트는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01`(N)이다. Task 6 종료본 전체 소스와 메타데이터의 사본·지문을 먼저 보존하고, N의 마지막 통합 단계를 수정한다. C39/C40, 과거 적용본·평가·실패·기대표·확인 원장은 수정하지 않는다. C40의 순수 제어 복원 helper와 N의 보호 4개 파일은 그대로 둔다.

## 기존 계획의 작업 범위

1. 원 재사용 파일, 새 코드·정책·생성 프롬프트·스키마, C40 helper, 검사 측 기대 파일의 정확한 전체 소스 목록을 확정한다. 모델 입력 생성기가 검사 측 기대 모듈을 읽거나 모델에 전달하지 않는지 확인한다.
2. 원 26개 사례·각 3회·후보와 기준선의 156개 일정 및 답변 원장을 보존한다. 현재 새 정책·검사 기준·소스·계획 연결만 고정한다. 계획 비교에서 제외하는 범위를 임의로 넓히지 않는다.
3. 명시한 새 실행 디렉터리에만 준비 자료를 만들고, probe와 evaluation 제어를 모두 pause·authorized=false로 끝낸다. 실제 권한 원문·허가, 실제 환경·전송 검사나 모델 평가는 만들거나 실행하지 않는다.
4. 실행할 검사 파일과 시나리오를 먼저 고정한다. 필요한 기존 검사와 새 소스·준비·제어·보고 연결 검사를 실행하고 원시 stdout/stderr/exit/source 지문을 새 폴더에 저장한다. 변경 없는 과거 suite를 단계마다 반복하지 않는다. 최종 전체 검사는 최종 소스에 대해 수행한다.
5. 중간 실패와 수정 이유, 원본의 전후 지문을 보존한다. 진행 중 새 파일이 생기는 일과 과거 불변 파일이 바뀌는 일을 구분한다. 구조 검사 통과를 의미 정확성·반복 일관성·M1 완료로 표현하지 않는다.

## 순환 없는 증거 연결

현재 source manifest가 `runtime/preparation-inputs.json`을 포함한다. 이 파일에 나중에 생기는 local proof를 다시 넣으면 검사 대상 소스와 검사 결과가 서로의 지문을 요구하게 된다. 먼저 고정하는 소스·정책·실행 파일 선택과, 검사 후 생성되는 근거 결합을 분리한다.

권장 순서는 **정적 소스와 계획 고정 → 로컬 검사 → 별도 검사·실행 파일 근거 결합 → 비활성 준비 좌표 생성**이다. 정확한 파일·경로·지문 대조는 유지한다. 파일 경로 또는 passed 문자열만 맞추는 것으로 바꾸지 않는다. source manifest가 자기 자신의 지문을 담도록 하지 않는다.

기존 `wholeflow-observation-proof-v02/proof-contract.mjs`의 8개 역할(conversation, accounting, dispatch, dispatch_factory, dispatch_coupling, controller, inspection, environment)과 원시 TAP의 테스트 이름·개수·경로·지문 대조를 유지한다. 실제 소스 결합과 문장 단위 실행 커버리지는 다르다. 같은 실행을 여러 역할에 연결하더라도 검사 수를 중복 합산하지 않는다.

Python unittest와 주입 오류가 있는 직접 CLI의 결과는 별도 형식으로 검사한다. 기대된 CLI 종료 1이나 Python 결과를 가짜 TAP 성공으로 바꾸지 않는다. 최종 소스가 바뀌었다면 이전 소스에 대한 성공 기록을 현재 성공으로 표시하지 않는다. 새 실행이 필요한 범위를 정하고 원시 증거와 함께 명시한다.

Task 6에서 고친 초기 로드, 작성기·신호·listener 초기화, 출력 중 취소의 복원 경계를 유지한다. 신뢰할 수 있는 복원 문맥을 확보한 후의 일반 파일 읽기·검사 실패는 보호 구간으로 연결한다. 실제 복원이 확인된 경우만 authorization=false이며, 복원 여부를 모르면 null이다. 이미 쓴 출력이나 첫 실패를 조용히 덮어쓰지 않는다.

## 로컬 실행 파일 확인과 실제 사전검사의 구분

읽기 관찰 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK07-RUNTIME-READ-OBSERVATION-v01.json`)은 기존 선택 실행 파일의 존재와 바이트 지문 일치만 확인했다. 실행 파일을 실행하거나 인증 정보를 읽지 않았다. 이것을 환경·전송 사전검사 성공으로 사용하지 않는다. Task 7에서는 최종 증거가 해당 실행 파일 선택에 정확히 결합되는지 확인한다. 준비 좌표가 필요한 실제 probe를 그 좌표 생성의 선행 조건으로 다시 요구하지 않는다.

## 실패 조건과 최종 인계

필요한 검사 파일 누락, 소스·계획·검사 근거의 버전 불일치, 모델 입력으로의 기대값 유출, 기존 실행 경로 재사용, 실제 권한의 자동 생성은 차단한다. 정상 비활성 준비는 새 폴더에서 inspectPrepared를 다시 통과하고 제어 원바이트·좌표·템플릿·복원 스냅샷을 연결해야 한다.

완료 인계는 최종 소스 지문, 검사 계획과 원시 결과, 정상·차단 조건, 보존 사본과 차이, 새 비활성 준비 위치, 명세·품질 검토에 필요한 정확한 입력을 포함한다. 실제 호출은 수행하지 않는다. 이후 별도 새 실행 근거와 현재 사용자 요청을 결합한 뒤 환경·전송·권한·제어를 검사하고 고정 156개 개발 비교를 한 번 실행한다.

새 독립 자료는 개발 비교 후 후보와 기준을 동결한 다음 작성한다. 필요한 R02 표현 동등성은 실제 자료를 제시해 실행 전에 사용자에게 확인한다. 기존 표현 동등성 승인을 새 자료로 확대하지 않는다. 최종 의미 확인도 기존 한정 승인과 구분한다.

R3_B=undetermined, user_final=not_run, approval_expanded=false, M1_complete=false, closed_trial_resume=false, automatic_retries=0을 유지한다. 금지 호출 0은 해당 로컬 검사 프로세스 범위이며 작업자·보조 에이전트의 전체 사용량을 뜻하지 않는다.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
