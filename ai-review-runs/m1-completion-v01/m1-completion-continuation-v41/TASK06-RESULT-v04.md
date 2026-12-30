Task6 QUALITY Q-01을 좁게 수정하고 새 로컬 증거를 동결했다. **SPEC 재검토 → QUALITY 재검토 → 루트의 새 저장 검증은 대기 중이며 Task6 종료·실행 준비 완료·M1 완료를 선언하지 않는다.**

준비 결과 출력 중 유효한 취소 신호가 들어오면, 출력 await가 끝난 직후 보호된 completion 안에서 signal.throwIfAborted로 확인한다. 이전에는 이 시점에 성공으로 반환돼 활성 제어가 남을 수 있었다. 이제 취소가 result-publication 단계의 실패로 이어져 원래 제어 복원을 시도한다. 최초 취소 원인과 후속 복원 실패는 기존 AggregateError 경로로 보존한다. 복원이 확인되면 evaluation_authorized=false이고 복원 실패 시 null이다. 이미 작성된 readiness·options·출력은 당시의 기록으로 그대로 남긴다.

제품 변경은 runtime/prepare-safe-evaluation.mjs의 출력 await 뒤 검사 한 줄이다. tests/control-restoration.test.mjs에 늦은 취소 후 복원, 늦은 취소와 복원 실패의 복합 오류, 조기 취소 검증을 추가했다. 취소 없는 정상 준비의 활성 유지와 비동기 Writable EPIPE도 기존 검증에서 통과했다. 정상 AbortSignal을 쓰는 exported API 범위이며 CLI signal 인수나 권한 우회는 추가하지 않았다.

| 검증 단위 | 원시 결과 | 최종 결과 |
| --- | --- | --- |
| Node 회귀·영향받은 source/inventory | TASK06-green-007-node/result.json | 59/59, exit 0, stderr 0바이트 |
| Python 부모 단위 검증 | TASK06-green-006-python/result.json | 32/32, exit 0; subprocess.run mock, 실제 자식 0 |
| 직접 guarded Node CLI 오류 조건 | TASK06-cold-cli-green-003/result.json | 보호 조건 6/6; 로컬 Node 프로세스 6개 |

각 cold CLI 제품 exit 1은 주입 오류의 기대값이다. 보호 조건 6/6 통과 및 수집기 exit 0과 제품 준비·평가 성공은 다른 지표다. evaluate/prepare-evaluation 각각에 downstream 세 파일 읽기 오류를 주입했고, capture 뒤 실제 보호 operation에 도달한 후 원래 제어 복원과 평가기 호출 0을 확인했다. 실제 N 파일은 오류 주입 때문에 변경하지 않았다. 최종 guard는 Node 2개·Python 1개·CLI observation 6개이며 Node 두 기록의 범위는 겹친다. 테스트·프로세스·인벤토리 및 과거 수를 합산하지 않는다.

제품 수정 전 RED는 TASK06-red-007-node에 보존했다. 56개 중 51개 통과·5개 실패로, 늦은 취소 두 조건의 Missing expected rejection과 stale metadata 세 실패를 구분한다. 새 GREEN은 publisher 대기 중 취소→publisher 정상 종료→복원→API 거부 순서를 확인하며 최초 원인·단계·복원 한 번·false/null 권한과 기존 출력 바이트를 검사한다. 과거 SPEC/QUALITY의 실패 증거나 합성 활성 제어를 사후에 수정하지 않았다.

메타데이터를 최종 검증 전에 갱신했다. v03 대비 바뀐 source는 prepare wrapper, 테스트, source-provenance.json, wiring/runtime-dependencies.json, source-manifest.json, prepared-plan.json, source-files.json의 7개이고 73개는 동일하다. 현재 source 80개·외부 pin 226개·유한 phase manifest 569개다. 이는 Task7의 최종 전체 의존성 폐쇄가 아니다. 원 26개 사례·156개 일정·answer ledger·정책, run wrapper와 Python 부모, Task5 동작, 보호 4개 파일과 C40 공유 경계는 유지했다.

v03 PINS SHA-256 fae9adb636df36c666860e7141da7ee0f923ee605e97eeff7f789f25f9b13d5c, 249369바이트를 기준으로 변경 전에 source 80개와 완료된 문서·검토 109개를 TASK06-repair-before-v03에 보존했다. 이전 evidence 8963개 파일·junction 16개, 최초 before snapshot 355개·허용 metadata 변경 외 현재 파일 348개, 이전 원본 그룹과 보호 파일을 대조했다. TASK06-diffs-v04/index.json은 v03 → v04의 7개 변경과 원본 파생 비교를 연결한다.

완료된 SPEC v03와 QUALITY v01/v02 증거는 역사 기록으로 포함하며 진행 중인 SPEC v04나 Task7 계획 자료는 제외한다. v03의 손상된 self-review와 교정된 UTF-8 문서, 패키징 helper 실패·부분 diff도 보존했다. 이번 inline helper 작성은 PowerShell 인용 오류로 Python 시작 전에 실패했으며 TASK06-helper-build-error-v04.json에 관찰 범위를 명시했다. 새 ASCII helper로 처리했고 이 오류가 제품 소스를 수정한 것은 아니다. 새 한국어 문서는 apply_patch로 작성하고 실제 UTF-8 한글을 검증한다.

N/execution-runs의 합성 fixture는 25개다. 실제 실행 grant·probe 승인·모델 평가 없이 명시적인 합성 표시를 유지하며 실제 평가·소스·공개 대상에서 제외한다. 물리적 파일 symlink 검증은 기존 EPERM으로 미확인이며, 강제 종료·전원 상실 복원도 보장하지 않는다.

전달 자료는 TASK06-PINS-v04.json, TASK06-EVIDENCE-v04.json, TASK06-PRESERVATION-v04.json, TASK06-SELF-REVIEW-v04.json·.md, TASK06-DOC-VERIFICATION-v04.json과 최종 원시 로그다. 독립 재검토 전까지 추가 소스 변경을 하지 않는다.

Task7의 최종 통합 suite·전체 source/readiness 폐쇄·별도 실제 준비 및 평가는 남아 있다. 변경 없는 긴 Task5 suite, 실제 모델·probe·인증·네트워크·Git, 새 실제 권한이나 닫힌 실험 재개는 수행하지 않았다. R3_B=undetermined, user_final=not_run, approval_expanded=false, M1_complete=false, closed_trial_resume=false, automatic_retries=0, final_wholeflow_closure=false, actual_execution_authority=false를 유지한다.
