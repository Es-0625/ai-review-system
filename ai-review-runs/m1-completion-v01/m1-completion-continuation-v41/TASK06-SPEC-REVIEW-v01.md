Task6 v01 SPEC 판정은 **NEEDS_REPAIR**다. 확정된 Important 항목은 1개이며 Critical 항목은 발견하지 않았다. 직접 Node 실행의 초기 모듈 로드 실패가 복원 경계보다 먼저 발생한다. 수정 후 새 SPEC 검토가 필요하며, 이 판정으로 QUALITY 검토나 Task6 종료를 승인하지 않는다.

검토 대상은 `TASK06-PINS-v01.json`의 고정 후보다. SHA-256은 `188c9ac4cb1fb2582598fa5329e937e41d4ecaecefb5c4ec341c5224f383c481`, 크기는 319535바이트다. `requesting-code-review`와 `verification-before-completion` 지침에 따라 소스·원시 로그·실행 스냅샷·변경 전 복사본을 직접 읽고 새 검증을 수행했다. 이 작업 폴더는 Git 저장소로 취급하지 않았다. 제품 소스와 기존 증거는 수정하지 않았다.

**I-01 — 직접 진입점의 cold import 실패가 복원 전에 탈출함 (Important, 요구사항 2·4·5)**

`runtime/run-safe-evaluation.mjs:6–7`과 `runtime/prepare-safe-evaluation.mjs:6–7`은 preparation/evaluation-binding을 정적으로 가져온다. 그 의존 경로의 `source.mjs:7`은 source-manifest/profile/prepared-plan을 모듈 로드 시 읽고, `preparation.mjs:15`는 preparation-inputs의 descriptor를 모듈 로드 시 읽는다. 따라서 해당 파일을 읽을 수 없으면 `captureEvaluationControl`과 `protectControl`에 도달하지 못한다. `entrypoint/evaluate.mjs:1–3`, `entrypoint/prepare-evaluation.mjs:1–3`의 정적 import 평가 실패는 각 진입점 본문의 try/catch보다도 먼저 발생한다.

새 증거 `TASK06-SPEC-COLD-IMPORT-PROOF-v01/result.json`은 evaluate/prepare-evaluation 각각에 대해 source-manifest, prepared-plan, preparation-inputs 읽기 실패를 주입한 6개 독립 cold process 관찰을 담는다. 각 관찰은 `EVIDENCE_UNAVAILABLE`, `wrapper_preservation_reads=0`, 쓰기 0, `active_control_unchanged=true`, `original_restored=false`를 기록했다. 먼저 같은 fixture의 핀된 복원 문맥을 guarded fixtureRoot로 검증한 뒤 활성 제어로 바꾸고 실패를 주입했다. 실제 N의 파일을 삭제하거나 변경하지 않았다. 금지된 프로세스·네트워크·인증 읽기 시도는 모두 빈 배열이었다.

이 증거의 범위는 **cold direct-entrypoint 모듈 import의 실패 위치**다. argv를 진입점 문맥으로 설정하고 import했으며, 실제 실행용 디렉터리나 실제 평가를 만들지 않았다. harness의 exit 0은 관찰 기록 저장의 성공이고 제품 실행 성공이 아니다. 이 v01 harness는 이후 import가 성공했다는 사실만으로 GREEN을 판정하는 용도로 재사용할 수 없다.

직접 evaluate를 사용하는 경우 이미 활성인 제어가 원래 비활성 바이트로 돌아가지 않는 영향이 있다. prepare-evaluation에도 같은 조기 실패 구조가 존재한다. Python execute-once 부모가 자식 오류 후 복원하는 경로는 별도로 유효하지만, 명시된 직접 Node 진입점 요구를 대신 충족하지 않는다. 기존 Node 테스트의 downstream 오류는 관련 모듈을 이미 가져온 뒤 발생하므로 이 경로를 검증하지 않는다. 강제 종료나 전원 상실과 달리, 이 항목은 정상적으로 잡을 수 있는 파일 읽기 예외다.

필요한 수정 범위는 다음과 같다.

1. 신뢰할 수 있는 최소 복원 문맥을 먼저 확보하고, preparation/evaluation-binding 등 downstream 의존성 로드는 `protectControl`의 operation 안에서 수행한다. 최초 로드 실패도 단계가 있는 원인으로 보존하고 복원을 시도한다. C40의 순수 helper나 기존 제어 schema를 변경하지 않는다.
2. 새 RED→GREEN 증거는 cold import뿐 아니라 보호된 준비·실행 operation의 실제 호출, snapshot capture, 기대한 오류 단계·원인, evaluator 호출 0, 원래 바이트 복원 확인을 포함한다. 실제 모델·probe·인증·네트워크를 호출하지 않고 guarded local seam을 사용한다. CLI에 override/권한 우회 인수를 추가하지 않는다.
3. 영향받은 소스 inventory·외부 핀·유한 phase manifest·실행 스냅샷·diff·자체 검토를 새 버전으로 갱신한다. v01 및 RED·실패 기록은 보존한다. 수정 후 새 SPEC 검토를 먼저 하고 이후 QUALITY로 진행한다.

**U-01 — Python preservation-before 경로 검사 차이 (미확인, 별도 확정 결함 수에 포함하지 않음)**

Node `control-records.mjs:34`는 `read()`의 safePath 검사를 통해 preservation-before를 읽는다. Python `execute-once.py:86`은 검증된 records 디렉터리 아래의 파일을 직접 읽어, 해당 파일 자체에 대한 safe_path 호출이 없다. 이 차이는 소스에서 확인했다. 하지만 `TASK06-SPEC-REDIRECT-PROOF-v01/result.json`의 실제 파일 symlink 생성 시도가 EPERM으로 거부되어, 이 환경에서 Python 수락/Node 거부를 실제 링크로 재현하지 못했다. 파일 시스템이 symlink를 지원하지 않는다고 결론 내리지 않는다.

좁은 보강 범위는 preservation-before 파일 자체를 Python safe_path로 검사하여 Node와 맞추는 것이다. 단위 검사로 파일 경로 검증이 읽기보다 먼저 수행됨을 검증하고, 실제 OS symlink 재현이 불가능했던 사실은 그대로 남긴다. 현재 근거로 임의 대상 쓰기나 소유권 우회가 발생했다고 주장하지 않는다.

| 요구 영역 | v01 검토 결과와 근거 |
| --- | --- |
| C40 순수 경계 재사용 | `protectControl/failureError/failureRecords`를 읽기 전용으로 사용한다. helper SHA-256 `51bafb2ad7eb6c93f506f34890648926b8a8e9b5ebedd6ff58c8889403eee158`, 1443바이트가 유지된다. C40 captureControl/57·84 실행 경로를 사용하지 않는다. |
| 최소 복원 문맥 | 핀된 좌표·별도 초기 제어·snapshot·정확한 소유 경로·고정 live target을 결합한다. 기존 pause/authorized=false/permission=null을 유지하고 run_id/preparation을 원본 제어에 만들지 않는다. 활성 live 바이트가 과거 바이트와 같아야 한다고 요구하지 않는다. 함수 진입 이후 downstream stale/missing은 보호되지만 I-01 때문에 전체 직접 진입점 요구는 미충족이다. |
| 명시적 새 실행 문맥 | A의 고정 run-v01 대신 runDirectory/preparationRef를 전달한다. 역사적 계획과 새 source/plan/prompt 결합을 구분하고 26 cases/156 schedule·기존 정책을 유지한다. Task7 readiness는 false다. |
| 준비 보호 | 함수에 진입한 뒤 활성화 시도·부분 쓰기·bound 검사·options/readiness 기록·비동기 EPIPE/출력 실패를 보호한다. 전체 성공일 때만 활성 제어를 유지한다. cold import 범위는 I-01에 따른 수정 필요다. |
| 실행 보호 | 함수에 진입한 뒤 readiness/options/permission/current-control/start/evaluate/completion/result 기록·출력 오류에서 복원을 시도한다. 첫 원인·복합 오류, 검증된 복원만 authorized=false, 실패 시 null, idempotent 복원을 유지한다. evaluator 최대 1회, receipt 기반 실제 수와 unknown=null을 유지한다. cold import 범위는 미충족이다. |
| 출력 소유권·CLI·import | 새 소유 execution directory 아래 고정 runtime-records와 독점 생성(wx/x/xb), 재사용·덮어쓰기 거부가 있다. imports에 모델·probe·쓰기 효과는 없다. 읽기는 존재하며 I-01의 원인이다. guarded local overrides는 CLI에 노출되지 않는다. |
| Python 부모 | 최종 C40 부모 실행기에서 파생되었고 N/entrypoint/evaluate.mjs 및 W cwd를 사용한다. 명령·로그 open·spawn·close·결과·실패 기록 오류를 보존하고 부모 복원을 수행한다. raw bytes·비정상 자식 코드·최대 1회 호출·CREATE_NO_WINDOW·재시도 0·동일 snapshot 복원 검증이 있다. U-01은 별도 미확인이다. |
| 테스트·보존 | 기존 최종 Node 44/44와 Python 31/31의 원시 결과는 확인했다. 새 SPEC은 I-01의 6개 실패 관찰을 추가했다. 이는 기존 제품 테스트 75개에 합산할 새 통과 수가 아니다. 보호4·원본49 등 보존과 metadata diff를 직접 검증했다. |

새 `TASK06-SPEC-EVIDENCE-v01.json` 검증은 오류 0을 기록했다. 현재 80개 소스가 PINS와 최종 Node/Python 각각의 80개 스냅샷과 일치한다. 외부 핀 226개, 유한 phase manifest의 569개 descriptor, 증거 index의 4814개 파일을 확인했고 8개 junction은 대상으로 따라가지 않고 링크 정보만 대조했다. 이 수들은 테스트 수 또는 최종 Task7 전이 의존성 폐쇄 수가 아니다.

변경 전 355개 스냅샷은 모두 그대로다. 현재 파일 348개가 같고 변경된 7개는 명시된 Task6 metadata다. Task5 소스 64개 중 57개 유지·7개 metadata 변경 및 16개 새 소스로 구성된다. 23개 변경 diff와 4개 파생 diff는 원본/현재 내용으로 다시 계산해 일치함을 확인했다. writeResult 원본·추출 fragment·diff의 핀도 확인했다. 보호4는 바이트 단위로 같다.

`TASK06-SPEC-PRESERVATION-v01.json`은 Task5 before의 dependencies175/documents49/prior_test_evidence50/original_sources49/protected_task1 4/task03_originals68/extra_originals3 그룹에 있는 현재 파일과 기존 snapshot을 직접 대조하여 오류 0, 고유 현재 파일 331개를 기록한다. 그룹이 겹치므로 합산하지 않는다. 원본 schema·enum·F01 requirement_stage 및 기존 승인 경계를 변경한 증거는 없다.

최종 Node raw 로그는 44 tests/pass44/fail0·exit0·stderr 0바이트이고 두 guard가 남아 있다. Python은 31 tests/pass31/fail0/errors0·exit0이며 stderr의 unittest 진행과 OK는 정상 출력이다. Python subprocess.run은 실제 execute_once 호출마다 mock된다. 테스트용 숫자 receipt의 실제 호출 집계를 모두 0으로 가정하지 않았다. guard 단위와 평가 receipt 단위는 별개다. 이전 Task5 123개나 C40의 역사적 수와 합산하지 않는다.

RED001의 Node 6개 음성 거부 성공은 미구현 API의 구현 완료 증거가 아니다. RED002는 downstream plan/source 검사를 capture에서 읽어 복원을 막았던 실패를 보존한다. 이후 링크·inventory·수집기 실패도 그대로다. `TASK06-collector-error-v01`은 tests_started=false인 SyntaxError이며 제품 테스트 통과로 계산하지 않는다. 최종 collector v02의 실행 스냅샷을 확인했다. 이번 SPEC에서 긴 Task5 wholeflow suite나 기존 44/31 suite를 재실행하지 않았다. 새 cold-import 관찰과 핀·보존·diff 검증만 수행했다.

Task6는 닫히지 않았다. Task7 전체 통합 검증·최종 source/readiness 폐쇄·별도 실제 준비와 평가는 남는다. 자연어 의미 정확성, 실제 모델 동작, M1 완료를 증명하지 않는다. 전원 상실·강제 종료·모든 저장소 실패의 복원은 이 예외 wrapper가 보장하는 범위가 아니다.

`R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, `closed_trial_resume=false`, `automatic_retries=0`, `final_wholeflow_closure=false`, `actual_execution_authority=false`를 유지한다. 새 실제 권한·probe·모델 호출·닫힌 실행 재개는 수행하지 않았다.
