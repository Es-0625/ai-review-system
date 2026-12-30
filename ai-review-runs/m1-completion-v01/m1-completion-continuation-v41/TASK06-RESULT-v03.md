Task6의 확인된 I-02 초기화 경계 문제를 수정하고 로컬 검증을 완료했다. **독립 SPEC 재검토 → QUALITY → 루트의 새 저장 검증은 대기 중이다. Task6 종료·Task7 완료·실행 준비 완료·M1 완료를 선언하지 않는다.** v01/v02 후보와 실패 기록, 원본은 보존했다.

신뢰할 수 있는 복원 문맥을 확보한 뒤 recordWriter를 만들면서 발생하는 경로 I/O 오류와 AbortSignal.any의 인수 오류도 보호 경계 안에서 처리한다. prepare/run의 작성기 초기화, run의 signal 구성 및 listener 등록을 protectControl.operation 안으로 옮겼다. capture와 보호 호출 사이에는 일반적인 I/O·인수 검증이 남아 있지 않다. 초기 작성기를 만들지 못해도 복원은 수행되며, 완료·결과 기록 실패가 첫 원인을 덮어쓰지 않는다. 복원 및 listener 정리의 후속 오류도 단계와 함께 보존한다. 복원이 확인된 경우에만 evaluation_authorized=false이며, 복원 실패 시 null이다.

새 회귀 검증은 두 writer EACCES 조건과 잘못된 API signal에서 같은 최초 원인, 원래 바이트 복원, 평가기 호출 0, listener 정리를 확인한다. 작성기·완료 기록·복원·결과 기록·출력의 복합 실패도 확인했다. invalid signal은 exported API의 조건이며 직접 CLI에는 signal 인수가 없다. 기존 ownership·snapshot·plan·readiness·permission 검사나 CLI 권한을 완화하지 않았다. I-01의 직접 CLI cold import 수정은 유지했고 U-01의 Python safe_path 순서도 유지했다. **실제 파일 symlink 생성은 기존 SPEC에서 EPERM으로 불가능했으며 그 물리적 검증 성공을 주장하지 않는다.**

| 최종 검증 단위 | 원시 결과 | 결과 |
| --- | --- | --- |
| Node 회귀·영향받은 source/inventory | TASK06-green-006-node/result.json | 56/56, exit 0, stderr 0바이트 |
| Python 부모 단위 검증 | TASK06-green-005-python/result.json | 32/32, exit 0; subprocess.run mock, 실제 자식 0 |
| 실제 guarded 직접 Node CLI 오류 조건 | TASK06-cold-cli-green-002/result.json | 보호 조건 6/6; 로컬 Node 프로세스 6개 |

직접 CLI는 evaluate와 prepare-evaluation 각각에서 source-manifest·prepared-plan·preparation-inputs의 읽기 오류를 주입한다. 실제 N 메타데이터를 바꾸지 않고 새 소유 합성 실행 디렉터리를 사용했다. 실제 entrypoint의 보호 operation에 진입한 뒤 지정된 오류와 단계가 보존되고, 원래 비활성 제어를 복원하며, 평가기가 호출되지 않는지 확인했다. **각 제품 exit 1은 오류 주입의 기대값**이며 보호 조건 6/6 통과와 별개다. 수집기 exit 0도 제품 실행 성공이 아니다. 최종 guard는 Node 2개·Python 1개·cold CLI observation 6개이고, Node 두 기록은 같은 프로세스 범위가 겹친다. 테스트·프로세스·인벤토리 수를 서로 합산하지 않는다.

TASK06-red-006-node에는 수정 전 실패를 보존했다. 53개 중 45개 통과·8개 실패이며, 의도한 초기화 관련 실패 5개와 당시 stale metadata 실패 3개를 구분한다. listener 정리 회귀는 이 RED에서도 통과했다. 새 최종 Node 56개라는 수에 이 과거 수나 Task5·C40 수를 더하지 않는다. 기존 cold RED, 불완전한 fixture 생성, 수집기 오류, SPEC 실패 증거도 그대로다.

메타데이터는 최종 검증 전에 고정했다. 현재 source 80개·외부 pin 226개·유한 phase manifest 569개다. v02 대비 변경 8개는 runtime 2개·test 1개·필수 metadata 5개이며, source 72개는 동일하다. TASK06-diffs-v03-final/index.json이 v02 → v03의 정확한 변경과 파생 원본 비교를 가리킨다. 26개 사례·156개 일정·answer ledger·정책, Task5 controller/sidecar, 보호 4개 파일, C40 공유 예외 경계는 유지된다.

v02 PINS의 SHA-256은 f6919f3723cc772fedd20dca26bfa9ee7090c429cb48f3febe441a45738956e0, 크기는 227142바이트다. v02 증거 7169개 파일과 junction 12개 정보, 수정 전 source snapshot 80개를 대조했다. 최초 before snapshot 355개와 허용 metadata 변경 외 현재 파일 348개, 이전 원본 그룹을 보존했다. v03 증거 묶음에는 완료된 구현·테스트 기록과 SPEC v01/v02만 포함한다. 진행 중인 SPEC v03 산출물은 루트가 나중에 종료 증거로 연결한다.

명시적인 SYNTHETIC-LOCAL-FIXTURE.json이 있는 합성 실행 디렉터리는 19개다. 생성이 중단된 1개와 과거·현재 오류 조건 18개이며, 실제 준비·실행 grant·probe 승인·평가로 취급하지 않는다. 실제 평가·소스·공개 대상에서 제외하고 실패 당시 기록을 덮어쓰지 않았다.

문서 작성 중 생긴 오류도 숨기지 않았다. 첫 v03 self-review helper는 오래된 key 이름으로 KeyError가 나서 중단됐고, 원시 실패와 부분 TASK06-diffs-v03 디렉터리를 보존했다. 새 v03b helper의 성공 결과와 TASK06-diffs-v03-final을 사용한다. TASK06-SELF-REVIEW-v03.md는 문자 인코딩 오류로 한글이 물음표로 저장돼 원본으로 보존했다. JSON 수치에는 영향이 없다. 새 TASK06-SELF-REVIEW-v03-UTF8.md를 Unicode 안전한 방식으로 저장하고 한글 바이트를 검증했으며, v03 PINS의 self_review_text는 이 수정 문서를 참조한다.

전달 파일은 TASK06-PINS-v03.json, TASK06-EVIDENCE-v03.json, TASK06-SELF-REVIEW-v03.json, TASK06-SELF-REVIEW-v03-UTF8.md, TASK06-DOC-VERIFICATION-v03.json, TASK06-repair-before-v02/before.json, TASK06-diffs-v03-final/index.json이다. 소스는 동결 상태다.

Task7의 최종 통합 suite·전체 source/readiness 폐쇄·별도 실제 준비 및 평가는 남아 있다. 변경 없는 긴 Task5 wholeflow suite를 반복하지 않았다. 실제 모델·probe·인증·네트워크 작업, 새 실제 실행 권한, 닫힌 실험 재개는 수행하지 않았다. 강제 종료·전원 상실 복원은 보장하지 않는다.

R3_B=undetermined, user_final=not_run, approval_expanded=false, M1_complete=false, closed_trial_resume=false, automatic_retries=0, final_wholeflow_closure=false, actual_execution_authority=false를 유지한다.
