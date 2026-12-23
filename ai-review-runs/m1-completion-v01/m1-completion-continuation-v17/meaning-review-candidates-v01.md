# 실제 의미 검사에서 추가 대조가 필요한 행

[결과 보고서](RESULT.md) · 원 판정과 근거 위치 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v17/meaning-review-candidates-v01.json`)

종료된 시험의 실제 AI 검사에서 `aligned`·`provisionally_aligned`·`not_applicable` 이외의 판정 행만 추렸다. 이 목록 자체가 오류 확정이나 사용자 의미 승인은 아니다. 중간 F01 검사와 최종 N05·기준선 검사는 분리하며, 전송 완료만으로 검사 유효성을 인정하지 않는다. `undetermined`가 허용된 미확정인지 새로운 누락인지는 해당 원문과 규칙을 대조해야 한다.

| 항목 | 검사 역할·호출 | 기준 | 원 판정 | 대화 관측 | 원 검사 이유 |
|---|---|---|---|---|---|
| D13-R1-candidate | f01_meaning #2 | M03 | violation | invalid | N001은 대상 미선택이 현재 상태 판단이 아니라 다음 검토를 막는다고 정확히 구분했다. 반면 N002는 스스로 ‘후속 검토’의 내용 문제라고 설명하면서 이번 산출물인 상태 판단과 그 완료 조건을 막는 항목으로 연결했다. |
| D13-R1-candidate | f01_meaning #2 | M05 | violation | invalid | C03의 not_met는 빈 완료 조건과 맞지만, 그 이유와 N002는 이번 상태 판단에 무엇이 부족한지가 아니라 대상 선정 뒤의 검토 기준을 가리킨다. 대상 미선택에 따른 C04=not_met, 새 정보가 생길 때까지의 보류, 별도 비차단 과제가 없는 C05의 빈 연결은 원문과 맞는다. |

R3-B 미확정·기존 승인 범위·원출력·원판정을 유지한다. 이 목록을 근거로 실패 역할을 재호출하거나 판정을 덮어쓰지 않는다.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
