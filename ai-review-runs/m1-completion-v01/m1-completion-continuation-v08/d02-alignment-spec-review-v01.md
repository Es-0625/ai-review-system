# D02 기대 정렬 첫 적용본 — 명세 검토

**판정: 계획상의 중대한 불일치1건으로 실제 실행 전 보완이 필요하다. 추가 구체적 문제는 발견하지 않았다.**

별도 검토 역할 `d02_expectation_spec`가 코드·실제 기록을 읽고 검토했다. 구현 보고의 주장을 그대로 승인하지 않았으며, 파일 변경·시험 재실행·모델 호출은 수행하지 않았다.

검토 대상은 `wholeflow-d02-expectation-alignment-v01/result.json`이며 SHA-256은 `bb65771e346e346df7edbb90f7b3c9ce1b7f509654f56a90dd506fe7a6a0d95d`다. 실제 새 평가의 결과가 아니다.

문제는 새 D02/P02 최초 STATE 설명이 supported를 현재처럼 대조하도록 남은 점이다. D02 사례150·574행, P02 사례150·545행의 설명이 `wholeflow-report-proposal-v04/expectations.mjs`29행을 통해 pending_source_comparison 항목이 되고 `wholeflow-report-proposal-v09/report.mjs`75행에 반영된다. 새 구조화 기대 unclear와 함께 표시되므로 역사적 설명이라는 제한만으로는 부족하다.

첫 계획이 한 위치만 바꾸도록 한 제한을 구현이 준수한 결과다. 구현자의 임의 승인 확대나 사용자 원문 문제로 판단하지 않는다. [계획 보완](criteria-alignment-amendment-v02.md)에 따라 같은 기준의 두 복제 설명을 현재 unclear와 정렬한 새 버전을 만든다. 첫 적용본과40개 로컬 통과는 보존한다.

나머지는 요구에 맞았다. D02/P02의 정확한 한 필드 차이, P02 표현 확인의 파생 연결, 호출 순서와 비동기 처리 후 재검사, 준비 이력 연결, runtime 격리 및 최종156개 검사 조건을 확인했다. 검토 중 지정865개 연결·188개 원본·132개 runtime·17개 스냅샷의 현재 해시가 일치했다. green40/40 exit0, red2개 기대 실패 exit1을 기록에서 확인했으며 이를 새로 실행한 검사로 세지 않는다.

옛17유효·1무효·138미실행·85호출 및 D02 불일치는 유지된다. baseline-contract actual-v01/v02는 모두 없고 실제 준비도 하지 않았다. 품질 검토는 명세 문제 해소 뒤 진행한다. R3-B=undetermined, 전체 user_final=not_run, approval_expanded=false, M1_complete=false다.
