Task6 v04는 QUALITY Q-01의 준비 완료 시점 취소 문제만 수정한 후보다. 소스와 최종 로컬 증거를 동결했으며 독립 SPEC 재검토, QUALITY 재검토, 루트의 새 저장 검증은 대기 중이다. Task6 종료·실행 준비 완료·M1 완료를 선언하지 않는다.

prepareSafeEvaluation의 보호된 completion에서 publishResult를 await한 직후 signal.throwIfAborted를 호출한다. 유효한 AbortSignal이 비동기 출력 중 취소되면 기존 result-publication 단계의 실패로 처리되고 원래 제어를 복원한다. 취소 원인을 그대로 보존하며 복원도 실패하면 두 오류를 순서대로 남긴다. 복원이 확인된 경우에만 evaluation_authorized=false이고, 실패하면 null이다. 이미 저장된 readiness·options·출력 바이트는 덮어쓰지 않는다.

실패 테스트를 제품 수정 전에 실행했다. TASK06-red-007-node는 56개 중 51개 통과·5개 실패였다. 늦은 취소 두 조건은 정확히 Missing expected rejection으로 실패했고, 다른 세 실패는 변경된 테스트가 아직 반영되지 않은 metadata pin 때문이었다. 조기 취소 검증은 그때도 통과했다. 이후 보호된 completion의 한 줄과 필수 메타데이터를 변경했다.

| 최종 검증 | 결과 | 해석 |
| --- | --- | --- |
| Node | 59/59, exit 0, stderr 0바이트 | 늦은 취소·복원 복합 실패·조기 취소 및 기존 성공·EPIPE·경계·인벤토리 |
| Python | 32/32, exit 0 | subprocess.run은 mock, 실제 자식 실행 0 |
| 직접 guarded Node CLI | 보호 조건 6/6 | 실제 로컬 프로세스 6개, 각 제품 exit 1이 기대값 |

새 두 늦은 취소 검증은 publisher가 실제 Promise를 기다리는 동안 정상 controller로 취소한 뒤 출력을 정상 종료한다. 호출 거부, 같은 최초 원인, result-publication 단계, 복원 한 번, false 또는 null 권한, 이미 작성한 바이트 보존을 확인한다. 취소 없는 준비는 기존대로 활성 상태를 유지하며 조기 취소는 활성화·출력 전에 거부된다. 비동기 Writable EPIPE 검증도 통과했다. Python mock과 직접 CLI 프로세스 수, 과거 테스트 수는 합산하지 않는다. 최종 guard 9개 중 Node 두 기록은 같은 프로세스 범위가 겹친다.

v03 대비 source 변경은 7개이고 73개는 같다. 변경은 prepare wrapper 1개, 테스트 1개, provenance·wiring·manifest·plan·inventory 메타데이터 5개다. 현재 source 80개·외부 pin 226개·유한 phase manifest 569개이며 최종 검증 전에 메타데이터를 갱신했다. 원래 26개 사례·156개 일정·answer ledger·정책, run wrapper, Python 부모, Task5 controller/sidecar와 보호 4개 파일, C40 공유 helper는 유지된다. CLI 인수나 권한 우회는 추가하지 않았다.

TASK06-repair-before-v03에는 v03 source 80개와 완료된 package·검토 문서 109개를 변경 전에 보존했다. v03 증거 8963개 파일과 junction 16개를 대조했고 링크를 따라가지 않았다. 최초 before snapshot 355개, 허용 metadata를 제외한 현재 파일 348개, 기존 원본 그룹을 대조한다. 이미 완료된 SPEC v03 PASS와 QUALITY v01 NEEDS_REPAIR는 당시 후보의 역사 기록이며 새 후보의 판정으로 재사용하지 않는다. 진행 중인 SPEC v04는 이 구현 package에 포함하지 않는다.

N의 합성 실행 fixture는 이전 19개와 이번 cold CLI 6개를 포함한 25개다. 각 합성 표시는 유지되며 실제 준비·실행 grant·probe 승인·모델 평가로 취급하지 않는다. 실제 평가·소스·공개 대상에서 제외한다. 물리적인 파일 symlink 재현은 기존 EPERM으로 여전히 불가능했으며 성공을 주장하지 않는다.

v03의 손상된 한글 self-review, 교정된 UTF-8 문서, helper KeyError와 부분 diff, 기존 모든 RED·실패 증거를 보존했다. 이번 helper 작성의 PowerShell 인용 오류는 Python 시작 전 실패로 별도 관찰 기록을 남겼고 새 ASCII 파일 helper로 처리했다. 이 문서는 apply_patch로 새로 작성하고 UTF-8 한글 코드포인트를 검사한다. source·테스트에는 그 문서 오류의 영향이 없다.

실제 모델·probe·인증·네트워크·Git 작업은 하지 않았고 Task7 구현이나 긴 Task5 wholeflow 재실행도 하지 않았다. 강제 종료·전원 상실 복원은 보장하지 않는다. R3_B=undetermined, user_final=not_run, approval_expanded=false, M1_complete=false, closed_trial_resume=false, automatic_retries=0, final_wholeflow_closure=false, actual_execution_authority=false를 유지한다.
