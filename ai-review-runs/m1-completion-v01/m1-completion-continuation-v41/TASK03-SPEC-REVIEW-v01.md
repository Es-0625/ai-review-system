# Task 3 독립 명세 검토 0.1

상태: **수정 필요**. 독립 검토자 `/root/c41_overlay_spec`의 실제 파일·저장 증빙 대조 결과를 기록한다. 검사 재실행과 코드 수정은 하지 않았다.

1. 기준선 역할의 J02가 `provisionally_aligned`를 범위 구분 없이 제시하지만 원 `understanding[].status`는 `aligned/violation/undetermined`만 허용한다. 새 `prompt-overlay/materials.mjs:31`과 `baseline_meaning.txt:27`의 역할 설명은 J08/M07만 구분하므로 상태명 대응을 명시해야 한다. 원 `wholeflow-baseline-meaning-proposal-v03/contract.mjs:14,48` 및 `prompt.txt:13`과 대조했다. 현재 합성 검사는 직접 올바른 aligned를 만들므로 이 모호성을 검출하지 못한다. 보호된 공통 J/SB와 원 스키마를 유지하고 역할 설명·잘못된 enum 거부 회귀를 보완한다. 이는 프롬프트 계약 모호성(P2)이며 실제 모델 실패 관측은 아니다.
2. PLAN:82와 SOURCE-MAP:380·384·388·392의 rendered/ 위치는 실제 네 역할 파일 위치와 다르다. 실제 bindings:75·130·170·215, 코드·검사·지문은 일관된다. 원본을 보존한 [배치 보완 기록](TASK03-LAYOUT-ADDENDUM-v01.md)으로 실제 위치를 명시하며 검사나 동작을 완화하지 않는다.

그 외 현재 34개 파일·외부 pin 62개·직접 외부 import 47개, 원본 49개·Task 3 원본 68개·보호 4개와 보존 snapshot이 일치했다. 네 역할 본문을 공통 정책에서 독립 재구성하고 저장 wire의 input/schema/original/effective/full/output 지문을 대조했다. 캐시 뒤에도 매 경계의 inspectPolicy 및 모든 lock/material/role-text 검사가 유지된다. dispatch/replay의 snapshotRequest가 동일하고 Task 2 F01 wrapper·원 transport·제어·실패 처리가 유지된다.

저장된 최종 59/59와 이전 55/59의 실패 원로그·snapshot·guard를 확인했다. Task 5 이전의 원 S wiring identity와 새 prompt refs 반환 경계는 명시되어 있다. 전체 제어기·실제 모델·자연어 품질·156개 준비 통과를 뜻하지 않는다.

다음: 위 1항 수정과 회귀, 배치 문서 보완 후 명세 재검토. 기존 결과는 덮어쓰지 않는다. R3-B 미확정·전체 user_final=not_run·승인 확대 없음·M1 미완료를 유지한다.
