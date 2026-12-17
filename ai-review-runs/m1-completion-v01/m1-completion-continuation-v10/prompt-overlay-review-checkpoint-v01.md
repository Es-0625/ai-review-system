# 공통 지침 명세 보완 기록 0.1

**M1 미완료. 공통 지침 v01은 로컬 69/69를 통과했지만 독립 명세 검토에서 PO-SPEC-001(P2) 한 건으로 FAIL이다.** 새 v02에서 해당 문제를 수정하고 명세 재검토 후 품질 검토를 진행한다. v01의 구현·69개 검사·실패 기록은 그대로 보존한다.

[명세 검토](prompt-overlay-spec-review-v01.md)의 문제는 종료 요약의 상태 우선순위다. factory 실패와 저장 가능한 unavailable trace가 함께 있으면 작성기는 failed를 먼저 선택하지만 읽기 검사는 unavailable을 요구한다. 좁은 메모리 반례로 실제 reader의 거절을 확인했다. 진행 차단·원응답·원 receipt·계수는 유지되지만 재검증 가능한 종료 요약을 반환하지 못한다. 새 구현은 두 곳이 같은 규칙을 사용하도록 맞추고, 원 factory를 이용한 로컬 가상 실행에서 작성→저장→재읽기와 반복 finishTrace의 일관성을 확인한다.

다른 명세 항목은 한정 PASS다. 동일 공통 블록의 네 역할 전달, 나머지 세 역할의 원 지침 유지, 첫 await 전 입력·스키마 고정, 원 factory와 영수증 보존, 실제 전송 자료 대조, 실패·취소 원시 자료 참조 수집을 확인했다. 로컬 성공은 실제 모델의 근거 방향 정확성이나 통합 완료를 뜻하지 않는다.

| 증거 | 상태 |
|---|---|
| v01 최종 로컬 검사 | 69/69, 정상 종료 0, stderr 0, 실패·취소·생략·todo 0 |
| 원본·고정 소스 | 원 의존 파일 39개, 최종 source 55개 및 byte snapshot 55개 확인 |
| 로컬 호출 | explicit local runner 32회, 실제 모델 0회 |
| 주 작업의 읽기 전용 대조 | [고정 증거 검사](prompt-overlay-root-proof-readcheck-v01.json), 실제 inspector passed/48개 참조 |
| 독립 명세 검토 | FAIL: PO-SPEC-001 1건. 기존 69개 검사가 이 혼합 조합을 다루지 않음 |
| 독립 품질 검토 | 명세 보완·재검토 후 진행 예정 |

v01 고정 final proof SHA-256은 `8a34d5b9bb9458b3834c22a51ee9a445b8d5febeb8a8c69ff56620194a45de3f`, 명세 MD는 `b9769bb260f9039649e25c27fdf395206eb185991c1717df770ea0723c83d3bc`, JSON은 `0abc5089c248cb2c79485973de7d7751be6b3bbf03234770905805d6589f5c97`다. 이 실패를 삭제하거나 과거 통과 수에 새 검사를 더해 전체 통과로 표시하지 않는다.

후속 구현 위치는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v02/`다. 아직 고정 결과를 확인하기 전이므로 완료로 표시하지 않는다. controller·Worker·환경·prepare/execute·보고서 연결과 새 156개 실제 평가는 남아 있다. [통합 범위](observation-integration-boundaries-v01.md)를 따른다.

기존 원 시험은 CLOSED이며 재개·재채점·성공 합치기를 하지 않는다. R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false. 사용자 D10 한 필드·D11 한 근거 연결·A안 선택의 승인 범위는 그대로다.
