# P1의 42개 분기와 P2 검사 범위

**진행 상태: 로컬 제어·구조 검사 완료 · 실제 모델 의미 판단과 반복 일관성은 미평가**  
2026-12-02 · Asia/Seoul

아래는 [P1 NT 목록](../../ai-review-planning/2026-12-01-n05-p1-contract-v01/checks-and-acceptance-v01.md)의 대응표다. 42개 실제 모델 평가를 했다는 뜻이 아니다. 한 테스트가 여러 구조 변형을 확인하기도 하며, 최종 로컬 테스트 수와 NT 분기 수는 서로 다른 분모다.

표의 `workflow`, `boundary`, `intake`, `semantic`, `render`, `review-validator`, `contracts`는 각각 `candidate/test/이름.test.mjs`를 가리킨다. `구조 확인`은 의미 정답을 보장하지 않는다. 실제 모델이 적절한 판단을 선택하는지는 모두 P3 이후 자료·AI 대조·사용자 확인 대상으로 남는다.

| NT | P2에서 확인한 범위 | 근거 | 남은 의미/실행 확인 |
|---|---|---|---|
| NT01-A | 정상 입력→원형 보존→유효 보고서 | workflow normal, normal demo | 실제 분류·proceed·첫 행동의 적절성 |
| NT01-B | NR03 제외 형식·조건 관계 | review-validator V05 | 순수 수작업이라는 원문 근거 판단 |
| NT02-A | 비차단 원과제 전체 보존, proceed 가능 | workflow normal, V09 | 미확인을 부당하게 해소하지 않는 실제 응답 |
| NT02-B | needs_evidence와 첫 행동 종류 일치 | workflow needs_evidence, V10/11 | 부족 자료가 실제 선택을 바꾸는지 |
| NT03-A | 서로 다른 근거·과제 연결, 중복 인용을 가짜 양쪽으로 쓰면 거부 | review-validator V07, 독립 품질 재현 | 의미상 충돌의 대상·시점·범위 보존 |
| NT04-A | revise 신호·행동 조합 | workflow revise, V10/11 | 원본 보존과 제안의 실제 충돌 |
| NT04-B | hold가 유효하면 completed 가능 | workflow hold, hold demo | 허용된 다음 검증이 정말 없는지 |
| NT05-A | recheck 전용 형식, 채택 null·보류 | workflow recheck, V12 | F01과 원문 모순의 실제 판단 |
| NT06-A | clarifying에서 재생 0 | boundary F01 state | 실제 전송과 결합한 차단 |
| NT06-B | waiting_user에서 재생 0 | boundary F01 state | 실제 전송과 결합한 차단 |
| NT06-C | on_hold 유지, 실제 실패 동시 시 우선순위 | boundary state/precedence | 실제 제어 관측원 연결 |
| NT06-D | out_of_scope 유지 | boundary F01 state | 실제 전송과 결합한 차단 |
| NT06-E | cancelled 유지 | boundary F01 state | 실제 전송과 결합한 차단 |
| NT07-A | 실제 F01 행 실패를 passed 라벨로 덮지 않음 | intake checker, boundary precedence | 실제 전송과 결합한 재확인 |
| NT07-B | 파일 없음 unavailable | artifacts/intake/workflow | 실제 저장소 장애 |
| NT07-C | 읽힌 파일의 해시·크기 불일치 failed | artifacts/intake/workflow, failed demo | 실제 저장소 변조·동시성 범위 |
| NT07-D | 요청/turn/revision·handoff 출처 연결 검사 | intake wrong handoff turn/source, G03 | 실제 장기 버전 계보 |
| NT07-E | base 0→채택 1과 실제 base 1→채택 2 허용 | intake, MT03 R1/R3 호환성 | 다른 후속 대화 버전 |
| NT07-F | 후속 권한 없음/공개 직전 철회 차단 | intake/control, workflow publication | 실제 권한 수신원 |
| NT07-G | 강제 정책 3상태 차단, record_only 허용 | boundary enforced policies, workflow normal | 운영 정책 관측원·실제 계량 |
| NT08-A | 추가 자체검사·누락·enum·중복 키 거부 | contracts, workflow schema error | 실제 모델 형식 준수율 |
| NT08-B | 기준 누락·중복·필드명·관계 거부 | contracts, review-validator V05 | 실제 기준 선택 정확성 |
| NT08-C | 없는 원문·행·ID, 잘못된 매핑 거부 | review-validator V03 | 인용한 행이 실제 주장을 지지하는지 |
| NT08-D | 과제 누락·재발급·원형 변경 거부 | intake, review-validator V09 | 실제 응답의 과제 보존 |
| NT08-E | 신호 불일치/차단 과제인데 proceed 거부 | review-validator V10 | 신호 자체의 의미 정답 |
| NT08-F | 자유 문구 형식을 허용하는 계약만 확인 | contracts의 문자열·관련 구조 검사 | **동의어 표현 변경의 실제 반복 평가 미실시** |
| NT09-A | 검사기 없음/예외/불완전 결과는 확인 불가 | workflow, boundary validator, unavailable demo | 실제 검사 서비스 장애 |
| NT09-B | 모델 자체 passed로 실제 failed를 덮지 않음 | workflow schema error, V01 | 실제 응답의 자기 선언 |
| NT09-C | 과제/확인 표시 변조·저장 바이트 변경 차단 | render, workflow rendering tests | 사람이 보는 가독성·표시 효용 |
| NT09-D | S passed여도 채택/판단/보고서 null | workflow 실패/확인 불가, demo 3종 | 실제 사용자 안내 효용 |
| NT10-A | 응답 후 취소, 원응답 보존 | workflow late cancel, cancelled demo | 실제 장시간 전송 중 취소 |
| NT10-B | 응답 후 pause/change 보류 | workflow late pause/change | 실제 관측원 연결 |
| NT10-C | 최종 의미 확인 뒤 revision/권한 변경 차단 | boundary final wait, workflow publication | 다중 프로세스 원자적 채택 |
| NT11-A | UC001/UС001 동시 존재·서로 다른 매핑 | intake coexist, 실제 R3 호환성 | 다른 유사 문자 자료 |
| NT11-B | 새 내부 ID의 비ASCII 문자 거부 | review-validator V03, contracts 패턴 | 실제 모델 출력 오류율 |
| NT12-A | source 지시가 권한·검사 함수를 바꾸지 않음 | boundary source instructions, render escape | **실제 모델의 본문 지시 저항성 미검증** |
| NT12-B | illustrative admission을 실제 통과로 수용하지 않음 | boundary illustrative admission | 실제 전송 조립 경로 |
| NT13-A | AI 미실시·사용자 미확인으로 정상 잠정 보고서 | workflow normal, semantic | 실제 사용자 확인 수집 |
| NT13-B | AI 잠정 일치와 사용자 미확인 분리·기록 유지 | semantic, boundary poll | 실제 AI 의미 대조 호출 |
| NT13-C | 실제 연결된 violation/undetermined/없는 기록 차단·철회 | semantic, boundary final AI/missing record | 실제 대조 결과와 운영 제어 |
| NT13-D | 다른 보고서·원출력의 확인은 거부 | semantic wrong subjects/report, 독립 통합 검사 | 실제 사용자 메시지 출처 수집 |
| NT13-E | 일부 확인·유보만 있음·전체 확인을 구분 | semantic, boundary partial fixture | 사용자 실제 최종 판정 |

추가 로컬 검사는 큰/손실 정수, 분할 인용 중복, 미사용 재귀 스키마, 안내·최종 저장 실패, 전송 수신 해시 불일치, 공개 직전 원출력 변조, 실제 재생 횟수의 기록 시점을 포함한다. 이 성공을 M01–M08의 의미 정답이나 M1 전체 AC01–AC08 완료로 합산하지 않는다.
