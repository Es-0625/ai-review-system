# 기존 제어·오류 근거의 현재 연결 범위

**기존 검사의 공통 코드 경계는 재사용할 수 있다. 변경된 프롬프트·의미 판정·외부 연결까지 역사적 통과로 확장하지 않는다.** 새156개 실행과 병행한 읽기 전용 대조이며 새 입장 조건이나 검사 실행을 추가하지 않았다. 아래 직접 대조 수치는 별도 읽기 담당 `observation_entrypoint_spec`의 보고 범위다. root가 같은 전체 검사를 다시 실행한 수치가 아니다.

| 역사적 근거 | 현재 연결 | 한계·남은 확인 |
|---|---|---|
| 제어18항목: 대기·중단/재개·취소·권한 철회·입력 제한·전달 실패·record_only | W2 runner → conversations-v08 → f01-session-v04. 역사적 session-v02와 제어 본문 동일 | 두 import는 의미 validator v01→v03, 생성 prompt v01→v02로 변경됐다. 새 의미·전체 실행 결과는 별도 |
| E01–E04 오류9개: 형식·누락·없는 출처·failed·검사 부재/예외·전송 실패·TIMEOUT·늦은 취소 | 원 workflow·contract·artifacts·control-monitor가 현재 source249에 동일 해시로 포함 | F04–F06은 검사 보고서 소비 경계. TIMEOUT은 모의 사건이며 실제 모델 장애 재현이 아님 |
| 추가 F10–F13 4개 검사군 | 다른 출력의 passed 결합, blocking 삭제, 상태/행동 모순, budget 형식 경계의 핵심 검사·상태 기계·reply bridge 유지 | MT03 원출력에서 만든 가상 seed. 원 C13 D01 재실행이나 의미 정확성 증명이 아님 |
| 정식09: 140파일·2108/2108 | 현재 source249 중 원 candidate 경로28개와 general-m07 사본경로36개가 당시 snapshot과 hash/bytes 동일 | 사본36개는 경로가 다르다. 새 W2/O4/PO3·진입점 전체가 당시 정식09에서 실행됐다는 뜻이 아님 |
| 새 W2·관측·진입점 로컬 증거 | 새 연결부는 별도 source/proof와 독립 검토로 결합 | AC04/AC06의 실제 전체 흐름은 진행 중156 결과와 검사·채택·전달·제어를 대조해야 함 |

읽기 담당은 네 역사적 로컬 계획과 current source249의 동일 경로 공통62개 해시 및 실제 바이트, suite/fixture8개와 plan/TAP/stderr12개 지문, 성공·실패 summary6개를 대조했다. 기존 실패1건·2건을 통과 기록으로 교체하지 않았다. 정식09의 plan·summary·collected·common report·full proof5개 직접 참조를 확인했으며 candidate-lock574개 전체 재해시나645개 raw 파일 전체 재검증은 하지 않았다. source249의 SHA-256은 `3c09ef0d0a1d1a1d2821fe6b37b488aac6d0e47128c595f899c3a38defdbc250`이다. 이 수들은 서로 겹치므로 합산하지 않는다.

근거: [제어·오류](../wholeflow-control-fault-result-v01.json), [추가 오류](../wholeflow-extra-fault-result-v01.json), [정식09](../formal09-result-v01.json), 원 candidate 고정 목록 (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/formal-plan-09/candidate-lock.json`), [현재 source249](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-source-v02/manifest.json). 상대경로 기준은 원 inspectFormalCore의 candidateSnapshot(join(root,'candidate'))에서 확인했다.

새 로컬 검사·모델 호출·원본 수정·새 실행 gate 0. 과거 승인 범위, R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false를 유지한다.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
