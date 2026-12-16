# 새 대화 버전과 전송 팩터리 연결 — 로컬 검증 0.2

**최종 로컬 검증 3/3 통과. 부모 작업자의 독립 명세·품질 검토 대기. 제품 변경 0개, 실제 모델·프로브 0회.**

기존 coupling 0.1의 세 시나리오를 현재 검토된 대화 0.4에 연결했다. 기존 `createWholeflowTransportFactory` 0.1과 대화 영수증 감사 0.3을 그대로 호출한다. 실제 모델 정확성·사용자 의미 승인·M1 완료를 확정하는 검사는 아니다.

| 고정 시나리오 | 검증한 결과 |
|---|---|
| 후보 대화 | F01 생성·의미 검토 두 턴, 응답 연결, N05 생성·의미 검토의 7회 전송이 같은 팩터리를 통과하고 정확한 입력·출력 영수증으로 재집계됨 |
| 기준선 대화 | 기준선 생성·의미 검토 두 턴과 응답 연결의 5회 전송이 같은 팩터리를 통과하며 독립 이력을 유지함 |
| 외부 일시정지 | 첫 F01 의미 응답 바이트를 받은 직후 외부 제어를 pause로 바꾸면 채택과 응답 연결·후속 턴·N05가 차단됨. 실패 전송 영수증과 받은 바이트는 보존됨 |

후보의 F01 검토 요청에는 개발 기대 항목이 없고, N05·기준선 의미 요청에도 승인 정답을 추가하지 않는다. fixture는 이미 검토된 `wholeflow-policy-integration-local-v02/tests/conversation-fixtures.mjs`의 소유 사본이다. 바이트 단위로 확인한 차이는 생성 기록의 목적지를 이 새 로컬 폴더로 바꾼 것뿐이다. 기존 MT03 원출력을 로컬에서 재생하거나 가상 응답을 작성하며, 이를 새 실제 모델 출력으로 표시하지 않는다.

## 소스와 보존 범위

실제 가져오는 코드에는 conversation 0.4, F01 session 0.4·meaning 0.3, baseline workflow 0.7·meaning 0.4, N05 meaning 0.1이 포함된다. 제어기 0.10이나 보고서를 새로 실행했다고 주장하지 않는다. 요약·계획의 형식은 제어기 0.10 `inspectLocalChecks`가 요구하는 필드에 맞췄다.

최종 계획은 105개 파일을 실행 전에 해시로 고정했다. 그중 98개는 단일 테스트 진입점에서 재귀적으로 추적한 코드·명시 자료와 고정 fixture 입력이다. 나머지는 실행기·준비 기록·보존 목록이다. MT03-R1 E001·E002 JSON과 각 원출력, m07 fixture 두 파일, authored-review, N05 계획 자료를 모두 포함한다. F01 `rules.mjs`가 템플릿 URL로 읽는 `vendor/basis/f01-rules-v07.json`도 별도로 고정했다. 기존 기록 폴더를 넓게 훑어 모델 입력이나 검사 의존에 넣지 않았다.

동적 F01 규칙 파일의 SHA-256은 `64dd1ddb80190d77f60f9ee3a3daddcf1d2527b5cb467c352d6371d01283b566`이며 16,089바이트다. 정확한 절대 경로와 해시는 `proof-002/plan.json`의 `source_bindings[33]`(0부터 시작), 같은 계획의 `source_sha256`에서 해당 `record_ref`를 키로 한 항목, `proof-002/test-dependencies.json`의 `dynamic_f01_rule_material`, `handoff.json`의 같은 필드에 연결되어 있다.

`preservation-before.json`과 최종 `proof-002/preservation-after.json`은 다음 507개 파일의 전후 일치를 확인한다.

- 기존 coupling proposal 2개와 기존 coupling local 전체 452개
- 현재 제품 파일 20개
- 현재 integration local 0.2의 코드·최상위 기록·proof-001·red-001 31개
- 변경하지 않은 factory와 audit 2개

기존 생성 기록을 새 폴더로 복제하지 않았다. 새로 생성한 fixture 기록은 모두 이 로컬 폴더의 `fixtures/conversation` 아래에 있다.

## 실행 기록

| 증거 묶음 | 실제 Node 결과 | 증거 요약 상태 | 사유 |
|---|---|---|---|
| `proof-001` | 3/3 통과, 정상 종료 0 | failed | 새 요약기의 정규식이 TAP 합계 `# todo 0`을 TODO 지시자로 오인 |
| `proof-002` | 3/3 통과, 정상 종료 0 | passed | 실제 테스트 행의 SKIP·TODO 지시자와 합계 행을 구분한 새 요약기로 검증 |

두 실행 모두 사전에 동일한 세 테스트, 반복 1회, 자동 재시도 없음으로 고정했다. 두 번째 실행은 요약기 원인 확인과 새 버전 작성 후 별도로 고정한 실행이다. 테스트·fixture·제품 코드는 그 사이 바뀌지 않았다. 첫 계획·원출력·빈 stderr·실패 요약·원본 실행기 7개를 보존하고 최종 실행 후 다시 확인했다. `verifier-correction.json`에 원인과 해시를 남겼다.

최종 `stdout.tap`에는 정확한 세 테스트 행과 단일 합계가 있다. 실패·취소·건너뜀·TODO는 모두 0이며 stderr는 0바이트다. 최종 source_unchanged는 true다. 공식 2,108개 검사, 기존 64개 통합 검사, 실제 모델, 인증·runtime probe, Git 작업은 실행하지 않았다.

## 인계

부모 작업자는 `handoff.json`과 `proof-002`를 독립 검토하고 필요한 dispatch_coupling 역할에만 연결한다. 이 묶음은 8개 역할 전체 증명서가 아니다. 이전 실제 평가의 수치·판정과 사용자 승인 상태는 변경하지 않았다.

로컬 결과의 `user_final=not_run`, `approval_expanded=false`, `R3_B=undetermined`, `M1_complete=false`를 유지한다. 미래 적용 범위의 사용자 검토나 새로운 의미 판단은 이 작업에서 처리하지 않았다.
