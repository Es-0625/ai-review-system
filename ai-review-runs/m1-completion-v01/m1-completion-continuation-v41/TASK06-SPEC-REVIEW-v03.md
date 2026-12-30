Task6 고정 후보 v03의 **SPEC 판정은 PASS**다. 확인했던 I-01·I-02가 해결됐으며, 이번 요구 범위에서 미해결 Critical/Important 항목은 없다. 이 판정은 Task6 SPEC에 한정한다. QUALITY 검토와 루트의 새 저장 검증, Task7 통합·최종 source/readiness 폐쇄는 별도이며 Task6 종료나 M1 완료를 선언하지 않는다.

검토한 `TASK06-PINS-v03.json`은 SHA-256 `fae9adb636df36c666860e7141da7ee0f923ee605e97eeff7f789f25f9b13d5c`, 249369바이트다. 전달된 결과 문서, 자체 검토 JSON, 읽을 수 있게 새로 작성한 `TASK06-SELF-REVIEW-v03-UTF8.md`, 최종 diff와 원시 기록을 대조했다. v01/v02 검토와 실패 기록은 수정하지 않았다. 제품 소스·실제 실행 권한·외부 서비스를 변경하지 않았으며 Git 상태를 근거로 사용하지 않았다.

**I-02 해결 — trusted capture 뒤 초기화도 보호됨**

prepare의 recordWriter 생성과 run의 recordWriter·AbortSignal 구성·SIGINT/SIGTERM listener 등록이 `protectControl.operation` 안에 있다. capture 완료와 보호 호출 사이에는 local 변수·문맥·callback 구성만 남는다. 이번에 식별한 통상적인 파일 I/O나 선택 인수 검증이 그 사이에 남아 있지 않다. 최소 capture의 소유권·snapshot·descriptor 검사를 약화하지 않았다.

새 독립 SPEC 실행 `TASK06-SPEC-INITIALIZATION-PROOF-v03/result.json`은 4개 격리 조건을 실제로 재검증했다. no-model guard가 적용된 로컬 fixture만 사용했고, 결과는 4/4였다. 이는 기존 제품 테스트에 합산할 새 제품 통과 수가 아니다.

| 독립 SPEC 조건 | 관찰 결과 |
| --- | --- |
| prepare recordWriter EACCES | 첫 원인을 유지하고 record-writer-initialization 단계로 실패, 원래 바이트 1회 복원 |
| run의 지속적인 recordWriter EACCES | initialization → completion → execution-result 실패를 각각 보존하고 원래 바이트 1회 복원 |
| 잘못된 exported API signal | signal-initialization/ERR_INVALID_ARG_TYPE 원인을 보존하고 복원 |
| listener 등록 후 readiness 실패 | 등록된 두 listener를 관찰한 뒤 실패·복원·정리를 확인 |

모든 조건에서 평가기 호출 0, forbidden_attempts=[], listener 수 원상 복귀를 확인했다. recordWriter가 초기화되지 않아도 복원 callback은 독립적으로 실행된다. 완료 기록과 결과 기록은 각기 별도 단계에서 한 번씩 시도하며, 앞선 초기화 실패를 덮어쓰지 않는다. 지속적인 I/O 오류에서 같은 조회가 여러 기록 단계에 나타나는 것은 자동 평가 재시도가 아니다.

run은 성공적으로 등록된 listener만 추적하고 복원 뒤 정리하며 finally도 안전하게 유지한다. 최초·복합 오류를 단계 순서로 보존한다. 복원이 바이트 단위로 확인된 경우만 `evaluation_authorized=false`이고, 복원 실패는 null/unknown이다. 기존 최종 Node 원시 검증에는 writer·완료·복원·결과 기록·출력의 복합 실패와 준비 초기화 이후 복원 실패가 포함된다.

invalid signal 재현은 exported API 범위다. 직접 CLI에는 signal 인수나 dependency override 인수를 추가하지 않았다. OOM·전원 상실·전역 runtime 교체·외부 listener hook은 이번 검증 보장의 범위가 아니다.

**I-01 해결 유지 — 실제 cold CLI 보호 operation 검증**

preparation/evaluation-binding의 downstream import는 trusted capture 뒤 보호 operation 안에서 수행되고, readiness·bound 검사·평가기 함수를 await한다. 최종 `TASK06-cold-cli-green-002`의 6개 조건을 command·stderr·observation·fixture snapshot에서 다시 검증했다. 단순 import 성공을 통과 근거로 사용하지 않았다.

evaluate/prepare-evaluation × source-manifest/prepared-plan/preparation-inputs 각각에서 wrapper의 preservation-read 1회가 주입 오류보다 먼저 발생했다. source-manifest는 source-binding/ENOENT, 나머지는 readiness/EVIDENCE_UNAVAILABLE로 기록됐고 원래 제어 바이트가 한 번 복원됐다. evaluate는 execution receipt의 invocation 0을 확인했으며 prepare는 활성화 전 readiness 실패 경로다. model/bound 디렉터리는 없고 forbidden_attempts는 빈 배열이다.

이 증거는 **실제 guarded 로컬 Node CLI 프로세스 6개**다. 오류를 주입했으므로 각 제품 자식의 exit 1이 기대값이다. 6/6 보호 조건 통과, collector exit0, 제품 실행 성공, 모델 호출 수는 서로 다른 지표다. 실제 제품 source 파일을 삭제하거나 변경하지 않았으며, 핀된 현재 source 80개가 세 최종 실행의 사전 snapshot과 모두 일치한다.

**U-01 보강과 증거 한계**

Python preservation-before 파일 자체의 safe_path 검사가 읽기보다 먼저 실행되는 구현과 단위 검증은 유지됐다. 이 좁은 Node/Python 경로 검사 일치는 확인됐다. v01에서 실제 파일 symlink 생성은 EPERM으로 실패했으므로, 물리적 OS symlink 재현은 여전히 unavailable이다. 파일 시스템의 지원 여부나 실제 우회 성공을 주장하지 않는다.

전체 Task6 요구사항의 최종 대조 결과는 다음과 같다.

| 요구 영역 | 최종 확인 |
| --- | --- |
| 순수 C40 경계 재사용 | protectControl/failureError/failureRecords를 읽기 전용으로 사용한다. helper SHA-256 `51bafb2ad7eb6c93f506f34890648926b8a8e9b5ebedd6ff58c8889403eee158`, 1443바이트가 동일하다. captureControl/57·84 실행 경로를 재사용하지 않는다. writeResult의 좁은 복사 출처·fragment·diff도 보존된다. |
| 신뢰 가능한 최소 복원 문맥 | 핀된 준비 좌표·별도 초기 제어·snapshot·정확한 소유 경로·고정 live target을 먼저 결합한다. pause/authorized=false/permission=null 원본을 유지하며 run_id/preparation 필드를 원본 제어에 만들지 않는다. 현재 활성 바이트가 과거 바이트와 같아야 한다고 요구하지 않는다. 잘못된 소유권·snapshot은 쓰기 없이 거부한다. |
| 명시적 새 실행 문맥 | runDirectory/preparationRef를 전달하고 역사적 plan과 새 source/plan/prompt를 분리해 결합한다. mutable global root나 CLI test override를 추가하지 않는다. 실제 readiness는 Task7 전까지 false다. |
| 준비 보호 | 초기화·활성화 시도·부분 쓰기·inspect/options/readiness·비동기 stdout/EPIPE·출력 실패가 보호된다. 전체 준비 및 출력 성공만 활성 제어를 유지한다. 활성 제어는 기존 wholeflow action=none/authorized=true/permission descriptor 계약이다. |
| 실행 보호 | 초기화부터 readiness/options/permission/current-control/start/evaluate/completion/restoration/result/publication까지 실패를 보존한다. evaluator 최대 1회, 최초·복합 오류 유지, 복원 검증 및 idempotent 처리, retries0을 유지한다. 예정 수는 schedule.length=156을 검사하고 실제 수는 receipt를 읽으며 불명은 null이다. |
| 경로·기록·진입점 | 새 소유 실행 디렉터리 아래 runtime-records와 wx/x/xb 독점 생성을 유지한다. 기존 파일 덮어쓰기·닫힌 실행 재사용을 허용하지 않는다. 직접 CLI 인수 수를 검사하며 import만으로 쓰기·probe·모델 실행을 하지 않는다. 정상 read-only 검사는 실제 preflight나 실행 권한이 아니다. |
| Python 부모 | 최종 C40 부모에서 파생되어 N/entrypoint/evaluate.mjs와 실제 W cwd를 사용한다. 명령·raw 로그 open/close·자식 시작·결과·실패 기록·복원 오류를 보존한다. 비정상 자식 코드·최대 1회 호출·CREATE_NO_WINDOW·retries0·import 무동작·Node와 같은 바이트 복원 및 이미 복원된 경우 무재쓰기를 유지한다. |
| 의미 있는 정상·음성 검증 | snapshot/ownership 오류와 늦은 downstream 오류, 링크·기록 재사용, 부분 활성화, 출력 실패, unknown 복원, 복합 오류, 초기화 및 cold 직접 CLI 회귀를 구분한다. 새로운 실제 실행 권한을 시험 경로로 만들지 않는다. |
| 역사 자료·정책·한계 | 보호4·원본49 등 이전 그룹, 기존 schema/enum/F01 requirement_stage·승인 경계, 26 cases/answer ledger/156 schedule 및 정책을 유지한다. Task5 긴 wholeflow suite는 재실행하지 않았고, 자연어 의미 정확성이나 M1 완료를 이 로컬 검증으로 주장하지 않는다. |

최종 원시 단위는 Node **56/56·exit0**, Python **32/32·exit0**, 별도 cold CLI **6/6 보호 조건**이다. Node stderr는 0바이트다. Python stderr의 unittest 진행 및 OK는 정상이며 subprocess.run은 mock되어 실제 자식 실행 0이다. Node guard2/Python guard1/cold observation6은 범위가 다르고 Node의 두 guard 범위는 겹친다. 과거 Task5 123개·C40·이전 RED/GREEN 수 또는 독립 SPEC 4개 조건과 합산하지 않는다. 합성 receipt의 숫자·unknown을 실제 모델 호출 합계와 혼동하지 않는다.

최종 package 검증 `TASK06-SPEC-EVIDENCE-v03.json`은 **10121개 descriptor version 대조, 오류 0**을 기록했다. 이 수는 테스트 수가 아니다. source80/외부 pin226/유한 phase manifest569를 확인했고, source 목록은 실제 인벤토리 및 최종 Node/Python/cold snapshot과 같다. v02에서 runtime2/test1/필수 metadata5의 8개만 달라졌고 72개는 같다. 8개 repair diff와 4개 파생 diff를 원본·현재 바이트로 재계산해 일치함을 확인했다.

v01 증거4814/junction8, v02 증거7169/junction12, v03 증거8963/junction16을 각각 대조했다. junction은 대상으로 따라가지 않고 링크 정보만 확인했다. 이 증거 그룹들은 겹치므로 합산하지 않는다. 최초 before snapshot355개는 그대로이며 허용 metadata7개를 제외한 현재348개 파일이 같다. 원본49를 포함한 이전 그룹은 고유 현재 파일331개와 기존 snapshot에서 다시 확인했다. 역사적 26 cases·156 schedule·answer ledger·지정 정책 필드는 현재 prepared plan과 직접 비교해 동일했다.

합성 실행 fixture는 19개로 표시되어 있으며 실제 grant나 probe 승인 파일이 없다. 실패 당시의 기록은 사후 성공 상태로 바꾸지 않았다. 이 fixture들은 source·실제 준비·평가·공개 대상에서 제외한다.

패키징 오류도 최종 통과 수에 숨기지 않았다. 초기 helper KeyError와 부분 diff, 이전 collector SyntaxError 및 불완전한 fixture 생성은 원래 실패 기록으로 남는다. 손상된 `TASK06-SELF-REVIEW-v03.md`는 한글0·물음표548인 원본으로 보존했다. PINS가 가리키는 새 `TASK06-SELF-REVIEW-v03-UTF8.md`는 SHA-256 `8dad06645b3ca01e1d797954df457cdd8a72600dbdbdd648660b5e2c04b3c0b8`, 4266바이트이며 실제 한글867자·replacement0·물음표0을 확인했다. RESULT-v03도 한글1234자·물음표0이다.

`TASK06-SPEC-ARTIFACTS-v03.json`은 별도로 PRESERVATION-v03의 정확한 핀(`ebf620b917cde1c5deeb7b462e69987237fe48baf683261b27b9b0a458ff542e`, 5099바이트), 문서 교정·보존 기록, 완료된 package 실행의 exit0·stderr0을 확인했다. package 실행은 자기 자신을 PINS에 넣는 방식 대신 후속 종료 증거에서 연결할 수 있도록 별도로 핀했다.

이번 SPEC은 제품 소스를 수정하지 않았고 전체 Task5 또는 56/32 제품 suite를 중복 실행하지 않았다. 원시 증거를 새로 읽어 검증하고, 이전 I-02의 작은 격리 재현과 listener 정리 4개 조건만 독립 실행했다. 실제 모델·probe·인증·네트워크 작업이나 닫힌 실행 재개는 수행하지 않았다.

다음 단계는 동일한 고정 후보의 QUALITY 검토와 루트 검증이다. `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, `closed_trial_resume=false`, `automatic_retries=0`, `final_wholeflow_closure=false`, `actual_execution_authority=false`를 유지한다. 전원 상실·강제 종료·모든 저장소 실패의 복원은 보장하지 않는다.
