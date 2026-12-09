# 재개 안내

현재 실행은 종료됐고 결과가 저장돼 있다. 이 폴더의 실제 실행 명령을 다시 실행하지 않는다. 원출력·실패·AI 판정은 보존하고 새 변경과 시험은 별도 버전 폴더에서 진행한다.

1. [현재 결과](README.md)와 [전체 M1 위치](m1-position.md)를 읽는다.
2. 적용 코드는 [F01-BASIS-0.1 구현](../../ai-review-implementations/2026-12-01-f01-basis-v01/README.md), 고정 시험 자료는 [MT03 계획](data/multiturn-plan.json)이다.
3. 실제 원본은 execution/slots의 입력·출력·전송 기록과 execution/decisions의 AI 대조에 있다. 분석 JSON은 analysis/basis-results.json이다.
4. [사용자 확인 목록](user-review-items.md)의 미실시 상태를 유지한다. 과거 승인을 새 출력에 자동 적용하지 않는다.
5. 다음 권고는 N05 최소 검토 흐름 기획이다. 기존 기능–재사용 후보 대응표와 설계에서 필요한 범위만 선택하고 입력·출력·완료 기준을 먼저 확정한다.
6. 독립 신규 자료 검증은 나중으로 연기된 상태다. 이번 결과로 완료 처리하지 않는다.

현재 실행 고정: records/execution-freeze.json. 최종 저장 목록·해시: records/final-artifact-manifest.json. 구현 폴더에도 별도 최종 목록이 있다. 기록을 수정할 필요가 생기면 원본을 보존한 새 문서로 정정한다.
