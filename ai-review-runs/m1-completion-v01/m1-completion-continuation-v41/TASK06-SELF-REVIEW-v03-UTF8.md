Task6 v03의 I-02 수정과 로컬 검증을 마쳤다. 독립 SPEC 재검토, QUALITY 검토, 루트의 새 저장 검증은 대기 중이며 Task6 종료나 M1 완료를 선언하지 않는다.

신뢰할 수 있는 복원 문맥을 capture한 뒤 수행하던 recordWriter 경로 검사, AbortSignal 구성, signal listener 등록을 모두 protectControl.operation 안으로 옮겼다. capture와 보호 호출 사이에는 지역 변수·문맥·콜백 구성만 남아 있으며, 일반적인 파일 I/O나 인수 검증은 없다. 기록 작성기 초기화가 실패해도 원래 제어 복원은 그 작성기에 의존하지 않는다.

최초 오류의 원인과 단계, 후속 기록·복원 실패를 함께 보존한다. 복원이 확인된 경우에만 evaluation_authorized=false를 기록하며, 복원 실패 시 값은 null이다. 등록된 listener를 추적해 복원 뒤 제거하고 안전한 finally 정리도 유지한다. writer나 signal 초기화에서 실패한 경우 평가기 호출은 0이고, 새로 설치되지 않은 listener를 제거했다고 간주하지 않는다. 외부 listener hook, 전역 runtime 교체, OOM, 강제 종료·전원 상실은 이번 보장의 범위가 아니다.

새 RED에는 prepare/run의 writer EACCES 두 조건, 잘못된 exported API signal, 복원·기록의 복합 실패가 보존돼 있다. listener 정리 검증은 RED 단계에서 이미 통과했다. 당시 stale metadata로 생긴 실패는 의도한 초기화 실패와 구분한다. invalid signal은 API 조건이며 CLI에는 signal 우회 인수를 추가하지 않았다.

| 최종 검증 | 결과 | 범위 |
| --- | --- | --- |
| Node | 56/56, exit 0, stderr 0바이트 | 새 초기화 회귀와 영향받은 source/inventory |
| Python | 32/32, exit 0 | subprocess.run은 mock, 실제 자식 실행 0 |
| 직접 guarded Node CLI | 보호 조건 6/6 | 실제 로컬 프로세스 6개, 각 제품 exit 1이 기대값 |

직접 CLI의 오류 주입 종료 코드 1은 보호 조건 통과와 별개다. 최종 guard 기록은 Node 2개·Python 1개·cold CLI observation 6개이며, Node 두 기록은 같은 테스트 프로세스 범위가 겹친다. 과거 테스트 수와 합산하지 않는다. 실제 모델·probe·인증·네트워크 작업은 수행하지 않았다.

I-01의 cold import 수정과 U-01의 Python safe_path 순서는 유지된다. 실제 OS 파일 symlink 생성은 기존 SPEC에서 EPERM으로 불가능했으며, 물리적 symlink 검증 성공을 주장하지 않는다.

현재 source 80개, dependency 226개, 유한 phase manifest 569개다. v02에서 runtime 2개·test 1개·필수 metadata 5개를 변경했고 나머지 source 72개는 같다. v02 PINS와 증거 7169개 파일·junction 12개, 수정 전 source snapshot 80개, 완료된 SPEC v01/v02 기록을 보존했다. 최초 snapshot 355개와 허용 metadata 변경 외 현재 파일 348개, 보호 4개 파일, C40 공유 예외 경계, 이전 원본 그룹도 대조했다. 이는 Task7의 최종 전체 의존성 폐쇄를 뜻하지 않는다.

합성 N/execution-runs fixture는 19개다. 생성 도중 중단된 1개와 과거·현재 오류 조건 18개를 보존하며 실제 준비·grant·probe 승인·평가 결과로 사용하지 않는다. 실제 평가, source 인벤토리, 공개 대상에서 제외한다.

문서 생성 오류도 보존했다. TASK06-SELF-REVIEW-v03.md는 PowerShell→Python 전달 과정의 문자 인코딩 오류로 한글이 물음표로 저장됐다. 그 원본과 JSON을 수정하지 않았으며, 이 파일을 Unicode를 보존하는 apply_patch로 새로 작성했다. v03 package의 self_review_text는 이 파일을 참조한다. 별도 UTF-8 검증 기록에서 실제 한글 코드포인트가 존재하는지 확인한다. 앞선 self-review helper의 KeyError 실패와 부분 diff도 보존했으며, 성공한 v03b helper와 TASK06-diffs-v03-final/index.json을 사용한다.

Task7 구현이나 변경 없는 긴 Task5 wholeflow suite 재실행은 하지 않았다. final_wholeflow_closure=false, actual_execution_authority=false, R3_B=undetermined, user_final=not_run, approval_expanded=false, M1_complete=false, closed_trial_resume=false, automatic_retries=0을 유지한다.
