# Task 7 SPEC — 실제 비활성 준비 실패의 출력 계약 대조

판정은 **CHANGES REQUIRED**다. 새 Important S7-SPEC-003을 실제 비활성 준비 실패와 보존된 원시 결과에서 확인했다. Critical 0건·미해결 Important 1건이며, 최종 SPEC PASS는 발행하지 않았다. 앞선 두 발견의 정적 해결과 이번 실제 연결 실패를 구분한다.

| 완료 또는 실패한 범위 | 확인된 상태 |
| --- | --- |
| FREEZE-v04의 Node 통합 묶음 | 구현 담당자가 최종 197개 통과와 필수 guard 7개·source unchanged를 전달했다. 최종 SPEC 전체 판정으로 승격하지 않는다. |
| Python 최종 결과 | 저장된 `TASK07-final-002-python/result.json`은 32개 통과·exit 0·stdout 0바이트·완전한 guard·source unchanged다. |
| cold CLI 최종 결과 | `TASK07-cold-cli-final-002/result.json`은 6조건 통과, 실제 제품 종료는 각각 기대된 1이다. collector 통과와 제품의 의도된 오류 종료를 구분한다. |
| 실제 비활성 준비 | `TASK07-actual-preparation-v04/result.json`은 exit 1·source unchanged다. stderr 원문은 `failed_local_preparation`과 `642 !== 0`을 기록했다. 정상 준비 완료가 아니다. |

S7-SPEC-003은 `runtime/final-proof.mjs:98`의 모든 cold stdout에 대한 0바이트 요구다. FREEZE-v04의 보존 snapshot `TASK07-final-source-v02/056.mjs`(SHA-256 `ff86881bfb6ca47cc14b067ba8fc2a2b9a3757026eb36d6d23ca4af7c64fb650`, 10999바이트)를 읽어 확인했다. 현재 수정될 수 있는 소스를 바탕으로 실패 원인을 추정하지 않았다.

| entry | 누락 조건 | 저장된 stdout | stderr와 관계 |
| --- | --- | --- | --- |
| evaluate | source-manifest | 642바이트 | 단일 실패 JSON이 stderr의 `execution_result`와 정확히 같다. |
| evaluate | prepared-plan | 680바이트 | 같은 관계다. |
| evaluate | preparation-inputs | 694바이트 | 같은 관계다. |
| prepare-evaluation | 세 조건 모두 | 0바이트 | 기존 빈 stdout 계약과 일치한다. |

evaluate의 세 영수증은 `failed_execution_wrapper`, 복원 성공, `evaluation_authorized=false`, `evaluation_invocations=0`을 보존하며 제품의 `actual_model_calls`는 **null**이다. 별도로 완료된 로컬 guard가 확인한 호출 수 0을 제품 영수증의 null에 덮어쓰면 안 된다.

정확한 raw 지문·여섯 조건·실제 준비 실패·snapshot 연결은 `TASK07-SPEC-cold-output-v01.json`(SHA-256 `366407f7659224daf4a554ff47f17f656421398aa2f97efa6b2903b655851c6e`, 8115바이트)에 보존했다. 검토자는 추가 제품·CLI 실행을 하지 않았으며 기존 raw·exit·실패 결과를 수정하지 않았다.

필요한 최소 수정은 실행 종류에 맞는 typed 출력 검사다. evaluate는 stdout의 단일 JSON 영수증과 stderr의 `execution_result`를 정확히 대조하고, prepare-evaluation은 stdout 0바이트 조건을 유지한다. 영수증 누락·변조·추가 출력·중복 출력·null을 0으로 오해하는 경우를 차단하는 회귀 검사가 필요하다. 제품 출력 자체를 바꾸거나 원시 결과를 정규화·재작성해서 통과시키는 수정은 요구하지 않는다.

이 수정은 source adapter를 바꾸므로 새 소스 지문·계약·실행 증거로 다시 연결해야 한다. 기존 완료 결과는 그 당시 FREEZE-v04의 사실로 보존하며 새 소스의 통과로 재표시하지 않는다. 실제 준비 실패도 그대로 남긴다.

소스 읽기 lease는 부모와 구현 담당자에게 **해제**를 통보했다. 새 동결 후 정적 확인과 실제 준비·최종 PINS 검토를 다시 수행한다. `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, `closed_trial_resume=false`, 자동 재시도 0을 유지한다.
