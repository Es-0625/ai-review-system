# 재개 안내 — 중첩 테스트 관찰 연결 0.1

**M1 미완료 · N05-P3 · 이번 연결·차단 보완 완료 · 로컬 71/71·공통 수집/기능 통과 · 전체 증명 없음.**

현재 적용본은 이 폴더의 `candidate`다. [결과](results-and-remaining-observer-connection-v01.md), [집계](observer-connection-evidence-v01.json), [계획](observer-connection-plan-v01.md)을 먼저 읽는다. 고정한 3개 파일의 좁은 검사는 각 1회 완료됐으며 `records/connection-v01/local-run-01`을 재사용하거나 입력·실패를 덮어쓰지 않는다.

다음은 이전 `n05-formal-v01` 전체 실패에서 Node 문맥 누락46건·종료/관찰4건을 원시 기록의 부모/자식·실제 호출 경로와 대조하는 작업이다. 이번 연결로 설명되는 항목과 다른 시작·종료 문제를 나누고 보완·재실행 범위를 정한다. 과거 결과를 새 통과로 바꾸거나 전체 실행을 먼저 재개하지 않는다.

기존 시간 초과, 전체 로컬 증명, 실제 모델 의미·반복 일관성, 사용자 최종 확인, M1 AC01–AC08 종합은 남는다. R3-B 미확정·DEC01–DEC03 제한 승인·사용자 최종 의미 확인not_run을 유지한다.

사전 확인은 `application-audit.json`, 원본 확인은 `original-preservation-before.json`·`after.json`, 결과 대조는 `postcheck.json`이다. 실제 새 정상·오류 대조군과 변형 사본은 `records/nested-observer-cases`에 보존했다. 공개 사본은 원시 자료와 중복 사본을 포함하지 않으며 [공개 범위](PUBLIC-SOURCE-NOTES-observer-connection-v01.md)의 제약을 따른다.
