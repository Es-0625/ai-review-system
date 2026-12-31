# Task 7 SPEC 재검토 — FREEZE-v02

판정은 **CHANGES REQUIRED**다. 기존 S7-SPEC-001의 Worker·보조 코드 연결은 보완되었다. 별도 Important S7-SPEC-002를 긴 검증 실행 전에 정적 검토에서 발견했다. Critical 0건, 미해결 Important 1건이다. 실제 cold CLI 실패를 관측한 기록이 아니다.

검토 동결본은 `TASK07-FREEZE-v02.json`(SHA-256 `5b37abe5f8a0a4c51b5d73cbfbff74712b4dadc165f2d986f8a709ee23db02a0`, 257340바이트), source manifest는 SHA-256 `26bb60ecb35b69529264d1db520a7f27840cc85416766878e9fe0bad1e530be7`, 193432바이트다. 대상 소스 88개, flat manifest 626개, anchor 포함 지문 629개다.

| 발견 | 상태와 근거 |
| --- | --- |
| S7-SPEC-001: 비 import 코드 연결 누락 | 수정 확인. Worker 진입점 2개, reporter·observe·job-guard 및 그 Python 로더 2개가 경로별 지문으로 manifest에 포함되었다. `runtime/source-edges.mjs:28–44`는 module-relative URL·Worker·선택 보조 코드·프로세스 경계를 별도로 대조한다. `tests/source-closure.test.mjs:70–81`은 Worker 선언 누락·대상 교체·보조 코드 누락·새 미선언 Worker를 차단하는 회귀 검사를 추가했다. |
| S7-SPEC-002: cold CLI 준비 계약과 미확인 호출 수 | 미해결. 새 collector가 생성하는 경로가 고정 preload의 허용 형식과 다르므로 의도한 보호 캡처·오류 주입 단계에 도달하지 못한다. 그 경우 관측이 없어도 collector가 호출 수 0을 기록하는 문제가 함께 있다. |

S7-SPEC-002의 정확한 위치는 다음과 같다.

- `TASK07-cold-cli-v02.py:20`은 `t7c-f002-e-0-<8hex>`와 같은 이름을 만든다. 36행은 `final-002`만 허용한다.
- 같은 파일 45행은 `C41/TASK06-COLD-CLI-PRELOAD-v02.mjs`를 불러온다. 이 보존 preload 13행의 허용 정규식은 `^task06-cold-[rg]\d{3}-[ep]-[0-2]-[a-f0-9]{8}$`이다. 새 이름과 일치하지 않는다.
- assertion은 14–15행의 보호 캡처와 28행의 종료 관측 등록보다 앞선다. 따라서 이 계약 그대로 실행하면 의도된 cold 조건 검증 근거를 만들 수 없다.
- `TASK07-cold-cli-v02.py:60–61`은 observation 누락 또는 보호 검사 실패에도 `actual_model_calls`, `actual_probe_calls`, `actual_auth_reads`를 무조건 0으로 쓴다. 완전한 고정 관측·가드가 확인된 경우에만 로컬 검증 호출 수 0을 기록하고, 근거가 불완전한 경우에는 `null`과 미검증 상태를 유지해야 한다. 이는 제품 실행 영수증의 호출 수와 별개다.

`TASK07-SPEC-cold-contract-v01.json`(SHA-256 `415c9a45bcbde186355f9435178ebb72a5dfdc59433c1e65f3fc2baa17951c15`, 2395바이트)은 고정 preload에서 읽은 정규식과 collector 형식의 여섯 이름 예시를 순수 정규식으로 대조한 기록이다. 실제 Node·CLI·모델·probe·인증 실행은 0회이며, 실제 실패 결과로 집계하지 않는다.

수정은 보존된 C41 preload를 덮어쓰지 않고 새 정확한 collector/preload 계약으로 연결해야 한다. 수정된 계약과 collector 지문을 새 동결본에 고정하고, 기존 v01·v02 동결본·발견·취소된 원시 결과를 보존한다. Node/Python collector의 완전한 가드 확인 후 0, 미확인 시 null 구분은 v02에서 이미 반영되어 있으며 cold collector도 같은 증거 원칙을 적용해야 한다.

소스 읽기 lease는 S7-SPEC-002를 전달하면서 **해제**했다. 긴 최종 묶음의 시작 가능 판정과 최종 SPEC PASS는 발행하지 않았다. 새 동결 이후 원래 요구사항 전체와 실제 준비·최종 PINS를 계속 대조한다. `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, `closed_trial_resume=false`, 자동 재시도 0은 그대로다.
