# Task 7 구현자 자체 점검

구현자 관점에서 Task 7 로컬 구현과 새 비활성 준비 요구를 충족했다. 독립 SPEC·QUALITY 최종 승인과 부모 확인은 별도이며 아직 이 자체 점검에 포함하지 않는다.

| 점검 대상 | 확인 결과 |
|---|---|
| 범위와 보존 | 수정은 현재 N 버전에 한정했다. before80을 보존하고 원본 external226·보호4·C40 및 범위가 고정된 과거 자료의 지문을 다시 확인했다. 삭제0이다. |
| 지문 순환 | 정적 source/input과 실제 proof/runtime 읽기를 분리했다. 네 앵커는 proof·evidence-binding·coordinates에서 정확히 결합하며 미래 결과를 manifest에 다시 넣지 않는다. |
| 구성요소 목록의 false | 보호 renderer가 요구하는 source-files/dependency-files의 false를 유지했다. 전체 소스 결합은 최종 manifest와 네 앵커 검사로 판단한다. false를 무시하는 실행 우회는 없다. |
| 소스 범위 | literal/computed import, Worker URL, 자원, 프로세스 선택 보조 코드와 과거 자료 앵커를 구분했다. 선언 누락·대상 치환을 거부한다. source binding은 문장 커버리지 주장이 아니다. |
| 정책·gold 분리 | 보호 정책과 원래 gold·확인 자료를 바꾸지 않았다. 모델용 생성기 import 그래프 및 payload 분리 검사를 유지한다. |
| 계획 동일성 | 26 cases/3 repeats/156 schedule과 답변 ledger를 유지한다. 명시된 결합 필드 외 변경·순서 변조·추가 필드를 거부한다. |
| 실제 최종 증거 | FREEZE-v06 이후 source 불변 상태에서 Node199, Python32, 실제 cold6을 완료했다. 명령·원시 출력·종료값·소스 사본·필수 guard를 저장했다. |
| 원시 출력 | Node의 JSON 실패 영수증16과 TAP를 별도로 검증하고 정확한 바이트 구간만 파생했다. cold 출력은 entry별 정확한 JSON/빈 출력 계약으로 검증한다. 원본은 변경하지 않았다. |
| guard 완결성 | 비어 있는 guard, 필수 필드 누락, 비영 카운터, verified=false, evaluator·관측의 모순을 거부한다. 제품 null·필드 부재와 로컬 guard0을 구분한다. |
| Task 6 보호 | 신뢰 가능한 제어 snapshot을 먼저 확보하고 보호 범위 안에서 초기화·복원하는 기존 구조를 유지했다. 실패 원인·부분 이력·복원 실패 시 unknown을 보존하는 회귀를 최종 suite에 포함했다. |
| 실제 비활성 준비 | 새 task07-ready-v06의 build와 별도 inspectPrepared가 통과했다. 두 제어 pause/authorized=false, 정확한 snapshot, grant/probe/evaluation 부재를 확인했다. |
| 실패 기록 | final-001 중단, final-002 검사 성공과 actual-preparation-v04 실패, 미실행 v05 계획, RED/GREEN 기록을 모두 보존했다. 이전 결과를 새 소스의 검사로 바꾸지 않는다. |
| 집계 | 최종 Node suite는1회다. 8역할, 집중76/과거197 검사, 저장raw6행·메모리변조186, 실제 cold6 프로세스를 겹쳐 합산하지 않는다. |
| 공개 작업 | 최신 실제 사용 보조 코드만 PINS public_support_code에 별도로 표시한다. 공개 복사·GitHub 반영은 부모 작업이며 이 목록이 새 권한을 부여하지 않는다. |

실제 비활성 준비에서 전체 proof 검증이 통과했고, 별도 재검사에서도 source·plan·inventory·evidence·runtime 바이트·제어 상태를 확인했다. 더 큰 suite의 반복 실행을 완료 근거로 추가하지 않았다.

남은 범위는 독립 SPEC·QUALITY 최종 검토, 부모의 새 저장 근거 확인, 결과 공개다. 실제 환경/전송 probe, 모델 평가, 의미 정확도, 독립 데이터, 사용자 최종 판단은 수행하지 않았다. 물리적 symlink 시나리오의 이전 EPERM 관측은 미확인으로 남는다.

`R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, `closed_trial_resume=false`, `automatic_retries=0`이다. 로컬 guard가 확인하는0을 작업자·호스트 사용량이나 제품의 미확인 합계로 확대하지 않는다.
