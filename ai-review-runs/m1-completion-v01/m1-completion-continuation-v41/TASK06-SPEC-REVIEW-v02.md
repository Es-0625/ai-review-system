Task6 v02 SPEC 판정은 **NEEDS_REPAIR**다. v01의 I-01 cold import 결함은 수정됐고 U-01의 Python 검사 순서 보강도 확인했다. 그러나 최소 복원 문맥을 확보한 뒤 보호 함수에 들어가기 전의 초기화 오류가 복원을 건너뛰는 **I-02 Important 1건**을 새로 확인했다. Critical 항목은 발견하지 않았다. 새 수정과 SPEC 재검토 전에는 QUALITY 또는 Task6 종료로 진행하지 않는다.

검토 대상은 고정된 `TASK06-PINS-v02.json`, SHA-256 `f6919f3723cc772fedd20dca26bfa9ee7090c429cb48f3febe441a45738956e0`, 227142바이트다. v01 검토·실패 증거는 보존한다. 제품 소스, 과거 기록 및 실제 실행 권한을 수정하지 않았다. Git 상태를 근거로 사용하지 않았다.

**I-02 — snapshot capture 이후 초기화 예외가 보호 경계 밖에서 발생함 (Important, 요구사항 2·4·5)**

`runtime/prepare-safe-evaluation.mjs:10`과 `runtime/run-safe-evaluation.mjs:23`은 `captureEvaluationControl()`이 성공한 다음 `recordWriter(snapshot)`을 호출하지만 아직 `protectControl`에 진입하지 않는다. `control-records.mjs:75`의 recordWriter 초기화는 `safePath`를 통해 파일 시스템을 검사하며 오류를 던질 수 있다. 복원 대상과 원본 바이트가 이미 확보되어도 이 오류는 복원 callback으로 연결되지 않는다.

`TASK06-SPEC-INITIALIZATION-PROOF-v02/result.json`의 두 격리 관찰은 capture의 preservation·initial-control 읽기 이후 recordWriter의 record-directory realpath 검사에 한정하여 EACCES를 주입했다. 준비·실행 함수 모두 주입한 오류 자체를 그대로 던졌지만, `executionResult=null`, 쓰기 0, 활성 제어 유지, 원래 바이트 미복원이었다. 금지 시도는 빈 배열이며 실제 평가기는 호출하지 않았다. 실제 파일 권한을 바꾸거나 제품 경로를 삭제한 시험이 아니라, 통상적인 파일 시스템 조회 실패를 재현한 국소 I/O fault injection이다.

`runtime/run-safe-evaluation.mjs:25–28`의 signal/listener 초기화도 보호 구간보다 앞선다. `TASK06-SPEC-SIGNAL-PROOF-v02/result.json`에서는 exported `runSafeEvaluation` API에 잘못된 `signal: {}`를 전달했다. wrapper가 preservation을 한 번 읽은 후 26행 `AbortSignal.any`에서 TypeError/ERR_INVALID_ARG_TYPE을 던졌고, `executionResult=null`, 쓰기 0, 활성 제어 유지, 미복원이 관찰됐다. **직접 CLI에는 signal 인수가 없으므로 이 재현의 적용 범위는 exported API다.** 이를 직접 CLI signal 결함으로 표현하지 않는다.

capture 완료와 보호 진입 사이의 모든 초기화 문장을 함께 점검했다.

| 초기화 | 판정 |
| --- | --- |
| 두 wrapper의 recordWriter(snapshot) | safePath의 파일 시스템 조회는 통상적인 I/O 오류를 낼 수 있다. 두 wrapper에서 재현했다. |
| run의 AbortSignal.any | 잘못된 선택 signal 인수의 검증 오류를 재현했다. 정상 AbortSignal 및 사전 취소는 기존 보호 흐름과 구분한다. |
| AbortController 생성, local 배열·객체·context·callback 생성 | 메모리 부족이나 전역 runtime 교체를 가정하지 않으면 추가적인 통상 실패 경로를 확인하지 못했다. 별도 결함이나 새 시험 요구로 추가하지 않는다. |
| 고정 이름·정상 함수로 process.once 등록 및 process.off 정리 | 표준 runtime에서 별도 통상 입력 오류를 확인하지 못했다. 외부 newListener/removeListener hook 및 전역 메서드 교체는 이 작업의 요구 범위가 아니다. 초기화 위치와 안전한 정리는 함께 유지해야 한다. |
| Python capture 이후 try 전 local 변수 생성 | I/O나 입력 검증이 없는 local 초기화다. 추가 결함을 주장하지 않는다. |

필요한 수정은 한 묶음이다. 신뢰 가능한 capture 경계는 유지하되, 그 이후의 record-writer 생성과 signal 검증·listener 초기화를 보호 구간 안으로 이동한다. 초기화가 도중에 실패해도 원본 바이트 복원을 시도하고 확인해야 한다. 첫 오류와 복원·기록·정리의 후속 오류를 단계별로 보존하며, 확인된 복원만 `evaluation_authorized=false`, 실패한 복원은 null/unknown으로 남긴다. 부분적으로 등록된 listener와 초기화되지 않은 writer도 안전하게 처리해야 한다.

새 RED→GREEN은 이번 두 recordWriter EACCES 조건과 invalid API signal 조건을 포함해야 한다. 각 조건에서 trusted capture·최초 원인/단계·evaluator 0·복원 시도·원래 바이트를 확인하고, 후속 복원/기록 실패가 첫 원인을 대체하지 않는지 검증한다. 신뢰 불가능한 snapshot은 계속 쓰기 없이 거부해야 한다. OOM·전원 상실·전역 runtime 교체 시험이나 새로운 CLI override를 요구하지 않는다. v02와 실패 기록을 보존하고 새 패키지로 다시 SPEC 검토한다.

**v01 I-01 해결 확인**

두 wrapper는 preparation/evaluation-binding 정적 import를 제거하고, trusted capture 이후 `protectControl.operation` 안에서 동적으로 불러온다. readiness·bound 검사를 await하며, 실행기 호출 전에도 await된 함수 결합을 사용한다. 기존 소유권·계획·권한 검사를 삭제하거나 느슨하게 하지 않았다. CLI 인수 수 및 guarded local override 조건은 그대로다.

`TASK06-cold-cli-green-001`은 단순 import 관찰과 달리 실제 제품 entrypoint를 정상 argv로 실행한 **6개 guarded 로컬 Node 프로세스**다. evaluate/prepare-evaluation × source-manifest/prepared-plan/preparation-inputs의 6개 stderr·command·observation·최종 fixture를 각각 다시 읽고 검증했다.

| 확인 항목 | 여섯 조건의 실제 기록 |
| --- | --- |
| 보호 순서 | wrapper preservation-read 1회 → injected-read-fault 1회 |
| 오류 단계 | source-manifest는 source-binding/ENOENT; 나머지는 readiness/EVIDENCE_UNAVAILABLE |
| 복원 | 제어 쓰기 1회, original/initial-control/snapshot 최종 바이트 동일, authorized=false |
| 평가 | evaluate receipt의 invocation 0; prepare는 활성화 이전 readiness 실패. model/bound 디렉터리 없음 |
| 제한 | no-model guard가 preload보다 먼저 적용됨, forbidden_attempts=[], 실제 권한 파일 없음 |
| 종료 코드 | 제품 자식 각각 **1**. 오류를 주입했기 때문에 기대한 거부 결과이며 제품 실행 성공이 아님 |

6/6은 위 보호 조건의 수다. collector exit 0, 실제 모델 호출, 단위 테스트 수와 구분한다. 기존 `TASK06-cold-cli-red-002`의 같은 6개 조건은 preservation-read0·restore-write0·미복원으로 남아 있다. 첫 cold 수집기 `red-001`은 긴 Windows fixture 경로의 snapshot 생성 중 중단되어 Node 실행 0회이며, 제품 보호 시험으로 계산하지 않는다.

합성 fixture는 N/execution-runs에만 있으며 12개 RED/GREEN 기록과 생성 중단 1개가 명시적으로 표시되어 있다. SYNTHETIC-LOCAL-FIXTURE 표식, 실제 grant 부재, source 인벤토리 제외를 확인했다. 입력 파일 오류는 메모리 안의 제한된 읽기 주입으로 만들었으며 실제 N 소스 바이트를 삭제하거나 수정하지 않았다. 실패 fixture의 활성 모양 제어를 실제 승인이나 실행 준비로 해석하지 않는다.

**U-01 보강 확인 및 남는 증거 한계**

Python `execute-once.py:86`은 preservation-before 파일 자체에 safe_path를 적용한 뒤 읽는다. 새 단위 검사는 검증 실패 시 파일 읽기 전에 멈추고 live target을 쓰지 않는 순서를 확인한다. 이 좁은 일치 보강은 완료됐지만, v01의 실제 파일 symlink 생성은 EPERM이었다. 물리적 OS symlink 재현은 여전히 unavailable이며, 지원 여부나 실제 공격 성공을 주장하지 않는다.

최종 원시 결과는 Node **50/50·exit0**, Python **32/32·exit0**, 별도 cold CLI **6/6 보호 조건**이다. Node stderr는 0바이트이고 Python stderr의 unittest 진행과 OK는 정상이다. Python subprocess.run은 mock되어 실제 자식 실행 0이며, 별도 CLI 수집기의 6개 로컬 프로세스와 합산하지 않는다. Node guard2/Python guard1/cold observation6의 단위도 다르다. 기존 Task5 123개, C40 및 이전 실행 수를 더하지 않는다.

새 Node RED의 실패는 6개 비동기 await 검증과 당시 stale metadata 관련 실패를 포함하며, Python RED는 preservation 파일 경로 검증이 읽기보다 먼저 실행되지 않았음을 보여준다. 최종 증거에서는 모두 새 metadata와 source snapshot에 결합된다. 비동기 오류의 최초 cause와 기존 복합 오류·출력/EPIPE·복원 실패·unknown 처리 검증은 유지된다. 이 정상·음성 시험 성공이 새로 발견한 I-02 초기화 경계를 포함한다는 뜻은 아니다.

`TASK06-SPEC-RAW-v02.json`과 `TASK06-SPEC-EVIDENCE-v02.json`에 핀·증거 검증 결과를 기록한다. 현재 소스 80개는 최종 Node/Python/cold 세 실행의 snapshot 및 v02 PINS와 같다. v01 대비 runtime3/test2/metadata5의 10개 변경이며 나머지 70개는 같다. source/ownership/permission 검사 완화는 없다. 외부 핀 226개와 유한 phase manifest 569개, 보호4와 C40 순수 helper, 기존 26 cases/156 schedule·정책은 유지된다. 이 수를 Task7 최종 전이 의존성 폐쇄 또는 테스트 수로 표현하지 않는다.

v01의 PINS·검토·증거 4814개와 junction8, v02 증거 7169개와 junction12, 변경 전 snapshot355개 및 현재348개 보존·허용 metadata7개 변경을 별도로 대조한다. 원본49 등 겹치는 이전 그룹은 중복 합산하지 않는다. 10개 repair diff와 4개 파생 diff는 원본/현재 바이트로 재계산한 결과를 machine evidence에 남긴다. 기존 실패·불완전 기록은 성공으로 바꾸지 않았다.

이번 SPEC은 긴 Task5 suite나 최종 50/32 suite를 재실행하지 않았다. 원시 증거를 새로 검증하고 I-02의 세 초기화 실패 관찰을 추가했다. 추가 관찰의 harness exit0은 실패를 관찰하고 저장한 성공이지 제품 성공이 아니다.

Task6는 닫히지 않았다. Task7 전체 통합·최종 source/readiness 폐쇄·별도 실제 준비와 평가는 남는다. 자연어 의미 정확성·실제 모델 동작·M1 완료를 입증하지 않는다. `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, `closed_trial_resume=false`, `automatic_retries=0`, `final_wholeflow_closure=false`, `actual_execution_authority=false`를 유지한다.
