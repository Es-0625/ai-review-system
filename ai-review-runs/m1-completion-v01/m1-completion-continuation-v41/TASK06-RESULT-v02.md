Task6의 확인된 SPEC 수정 범위를 구현하고 새 증거를 고정했다. **독립 SPEC 재검토 → QUALITY → 루트의 새 저장 검증은 대기 중이다. Task6 종료·Task7 완료·실행 준비 완료·M1 완료를 선언하지 않는다.** v01 후보와 실패·SPEC 기록은 수정하지 않았다.

I-01의 직접 Node 진입점 문제는 준비·실행 래퍼의 정적 preparation/evaluation-binding import를 제거해 보완했다. 최소 복원 모듈만 먼저 가져오고 신뢰할 수 있는 snapshot capture를 완료한 뒤, `protectControl`의 operation 안에서 downstream 모듈을 불러온다. readiness·bound 검사와 실제 평가기 호출을 올바르게 `await`한다. 로드 오류와 동기·비동기 오류의 최초 원인·후속 실패·단계를 보존하며, 기존 소유권·계획·권한·readiness 검사를 약화하지 않았다. CLI 우회 인수는 추가하지 않았다.

U-01은 Python `capture_control`이 `preservation-before.json` 파일 자체를 `safe_path`로 확인한 뒤 읽도록 Node와 맞췄다. 새 단위 테스트는 경로 검사 실패 시 읽기 전에 중단되고 제어 파일을 쓰지 않는다는 순서를 확인한다. **실제 OS 파일 symlink 생성은 v01 SPEC에서 EPERM으로 실패했으며, 물리적 symlink 검증에 성공했다고 주장하지 않는다.**

최종 검증은 다음 세 단위로 구분한다. 과거 실행·C40·Task5 수와 합산하지 않는다.

| 검증 단위 | 최종 기록 | 결과 |
| --- | --- | --- |
| Node 단위·영향받은 source/inventory | `TASK06-green-005-node/result.json` | 50/50, exit 0, stderr 0바이트 |
| Python 부모 단위 검증 | `TASK06-green-004-python/result.json` | 32/32, exit 0; subprocess.run은 mock, 실제 자식 0 |
| 실제 guarded 직접 Node CLI 오류 조건 | `TASK06-cold-cli-green-001/result.json` | 6/6 보호 조건 통과; 로컬 Node 프로세스 6개 |

직접 CLI 검증은 evaluate/prepare-evaluation 각각에 source-manifest, prepared-plan, preparation-inputs 읽기 오류를 주입했다. 실제 N 파일을 삭제하거나 수정하지 않았다. 제품 entrypoint가 실제 argv로 실행되며, 단순 import 성공을 GREEN으로 사용하지 않는다. 각 조건은 다음을 확인했다.

- wrapper가 preservation을 읽은 후 지정된 downstream 읽기에 도달했다.
- 기대한 `source-binding` 또는 `readiness` 단계와 주입한 파일 오류가 보존됐다.
- 원래 비활성 제어를 정확히 한 번 복원했고 `evaluation_authorized=false`가 기록됐다.
- 평가기 호출은 0이며 model/bound 출력 디렉터리가 생기지 않았다. 프로세스·네트워크·인증 읽기의 금지 시도는 빈 배열이다.

이 여섯 CLI는 오류를 주입했으므로 **각 제품 종료 코드 1이 기대값**이다. 이는 보호 조건 6/6 통과와 다른 지표다. 수집기의 exit 0도 제품 실행 성공을 뜻하지 않는다. 반면 Python 단위 테스트는 실제 자식을 실행하지 않으며, 이 CLI 수집기의 로컬 Node 실행과 구분한다. 최종 guard 증거는 Node 2개·Python 1개·cold CLI observation 6개이며 단위나 중복 범위를 합산하지 않는다.

새 RED는 `TASK06-cold-cli-red-002`에 6개 실제 직접 CLI 조건의 복원 실패를 보존했다. `TASK06-red-005-node`에는 비동기 검사 await 실패와 당시 stale inventory 실패를, `TASK06-red-003-python`에는 preservation 파일 경로 검사 선행 실패를 남겼다. 첫 cold 수집기는 긴 Windows fixture 경로에서 snapshot 파일 생성 중 FileNotFoundError로 멈췄다. Node가 시작되기 전의 불완전 기록은 `TASK06-cold-cli-red-001/incomplete.json`에 남겼고, 이름을 줄인 v02 수집기로 새 증거를 만들었다. 기존 실패를 수정하거나 재실행해 덮어쓰지 않았다.

N/execution-runs에 새로 생긴 것은 명시적으로 `SYNTHETIC-LOCAL-FIXTURE.json`을 붙인 로컬 합성 fixture다. 기록된 RED/GREEN 12개와 생성 도중 중단된 1개를 보존했다. 실제 실행 grant·probe authorization·model evaluation 파일은 만들지 않았다. 이 fixture들은 실제 평가, 소스 인벤토리, 공개 대상에서 제외한다. 실패 당시의 합성 활성 제어를 사후 복원하거나 원래 기록을 고치지 않는다.

v01 대비 변경은 runtime 소스 3개, 테스트 2개, 필수 메타데이터 5개뿐이다. 나머지 기존 v01 소스 70개는 같다. 현재 소스 80개·외부 핀 226개·유한 phase manifest 569개를 최종 메타데이터 갱신 후 검증했다. 이 수는 테스트 수나 Task7의 최종 전체 전이 의존성 폐쇄 수가 아니다. 원래 26개 사례·answer ledger·156개 일정·정책, Task5 controller/sidecar, 보호 4개 파일, C40 공유 예외 경계는 유지된다.

v01 PINS SHA-256 `188c9ac4cb1fb2582598fa5329e937e41d4ecaecefb5c4ec341c5224f383c481`와 크기 319535바이트를 확인했다. v01 증거 index의 4814개 파일과 8개 junction 정보, 수정 전 소스 snapshot 80개, SPEC 증거를 대조했다. 최초 Task5 이전 스냅샷 355개와 변경 허용 metadata를 제외한 현재 파일 348개, 이전 원본 그룹도 그대로다. `TASK06-diffs-v02/index.json`은 v01 → v02의 10개 정확한 변경 비교와 원본 파생 비교를 담는다.

전달 파일은 `TASK06-PINS-v02.json`, `TASK06-SELF-REVIEW-v02.json`·`.md`, `TASK06-repair-before-v01/before.json`, `TASK06-diffs-v02/index.json`이다. 이전 v01 결과는 당시의 후보와 한계를 설명하는 역사 기록으로 유지한다. 최신 구현 상태와 검증 범위는 이 v02를 따른다.

Task7의 전체 통합 suite·최종 source/readiness 폐쇄·별도 실제 준비 및 평가는 남아 있다. 변경 없는 긴 Task5 wholeflow suite를 반복하지 않았다. 실제 모델·probe·인증·네트워크 실행, 새 실제 실행 권한, 닫힌 실험 재개는 수행하지 않았다. 강제 종료·전원 상실 복원은 보장하지 않는다.

`R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, `closed_trial_resume=false`, `automatic_retries=0`, `final_wholeflow_closure=false`, `actual_execution_authority=false`를 유지한다.
