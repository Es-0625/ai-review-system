# Task 7의 실패·중단·수정 기록

원기록은 수정하거나 재사용하지 않았다. 각 로컬 검사 폴더에는 실행 전 계획과 소스 사본, 명령, 원시 stdout·stderr, 실제 종료값, guard를 보존했다. 이 문서는 그 기록의 구분을 설명한다. 최종 결과는 별도 RESULT·PINS를 따른다.

| 기록 | 실제 결과 | 의미와 후속 조치 |
|---|---|---|
| red-001-task7 | 11개 중 3통과·8실패 | Task 7 미구현 경계를 먼저 확인했다. |
| green-001-runtime | 70/70 | 당시 구현 소스의 집중 검사다. |
| red-002-task7 | 13개 중 11통과·2실패 | 계산된 import 선언 및 정확한 명령 계약 누락을 드러냈다. |
| green-002-task7 | 13/13 | 해당 경계를 보강했다. |
| red-003-task7 | 14개 중 13통과·1실패 | 비어 있는 guard를 근거로 인정하는 문제를 드러냈다. |
| green-003-task7 | 14/14 | 고정 guard 유형별 필수 필드와 값 검사를 추가했다. |
| final-001-all | 중간 중단, 최종 TAP 집계 없음 | SPEC에서 Worker 진입 코드와 프로세스 선택 보조 코드의 소스 결합 누락을 발견했다. 해당 로컬 프로세스 종료를 확인한 뒤 수정했다. |
| red-004-task7 / green-004-runtime | 14/15 → 74/74 | Worker·프로세스 보조 코드 누락·치환을 거부하는 회귀를 추가했다. |
| FREEZE-v02의 cold 수집기 | 실행 전 정적 불일치 발견 | 새 경로 이름이 원 preload의 허용 규칙에 맞지 않았다. 원 preload는 보존하고 수집기만 새 버전으로 수정했다. 이 정적 발견은 cold 프로세스 실행 실패가 아니다. |
| FREEZE-v04의 final-002 | Node197/197, Python32/32, cold6/6 | 해당 소스에 대한 완료된 검사다. cold 제품 종료값은 모두 의도된 실패 1이며 이를 모델 평가 성공으로 해석하지 않는다. |
| actual-preparation-v04 | 실제 build-local 종료 1 | 모든 cold stdout이 비어 있다고 가정한 검증기 때문에 `642 !== 0`으로 차단됐다. 새 준비 디렉터리는 만들어지지 않았다. |
| red-005-task7 / green-005-runtime | 15/16 → 75/75 | evaluate의 stdout JSON과 stderr 실행 결과를 정확히 맞추고 prepare-evaluation의 빈 stdout 계약을 유지했다. |
| FREEZE-v05 | 새 final 검사 미실행 | SPEC에서 cold proof·행·관측의 필수 카운터와 verified 값 정합성 검사를 보강할 필요를 확인했다. |
| red-006-task7 / green-006-runtime | 16/17 → 76/76 | 필드 누락·비영 값·verified=false·평가기 관측 모순을 거부한다. |
| saved-cold-output-v02 | 기존 원자료 6행과 변조 186개 검증 | 원자료는 그대로 읽고 변조는 메모리 안에서만 만들었다. 과거 cold 프로세스 재실행은 0이다. 최종 검사 수에 더하지 않는다. |

중단된 final-001은 실제 Node 종료값 4294967295와 비어 있는 최종 counts를 그대로 보존했다. 당시 수집기에 상수로 기록된 모델·probe·인증 읽기 0은 종료 guard가 없는 중단 실행의 관측된 0이 아니다. 후속 해석 기록은 이 값을 미확인으로 구분하며 원파일은 바꾸지 않았다.

actual-preparation-v04의 실패는 검사 제품의 stdout/stderr 계약을 잘못 가정한 원인으로 확인했다. evaluate 세 조건의 stdout은 642/680/694바이트이며 각각 stderr의 `execution_result`와 같다. 준비 진입점 세 조건의 stdout은 0바이트다. 원제품 출력의 호출 합계 null과 준비 실패의 필드 부재를 로컬 감시 0으로 바꾸지 않았다.

FREEZE-v06은 이 출력 계약과 cold 감시 완결성을 포함한다. 최종 계획은 새 Node199/Python32/cold6이며 이전 197/32/cold6 결과를 새 소스 검사로 재귀속하지 않는다. 최종 수행 결과가 완성되기 전에는 이 계획을 완료 수치로 표시하지 않는다.

R3-B=undetermined, user_final=not_run, approval_expanded=false, M1_complete=false, closed_trial_resume=false, automatic_retries=0을 유지한다. 모든 작업은 로컬 구현·검사·비활성 준비 범위이며 실제 모델 평가, 환경 probe, 새 권한 부여를 실행하지 않았다. 로컬 테스트 guard는 작업자나 호스트 전체의 사용량을 측정하지 않는다.
