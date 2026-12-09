# M07 other 적용본 0.4 평가 기준

2026-12-05 · Asia/Seoul. 근거는 보존된 other 보완안 0.1이다. 우선순위는 **일관성 → 정확성 → 비용관리**이며, 현재 완료 범위는 구현·로컬 검사다.

## 세 가지 결과를 별도로 기록

| 결과 | 자동으로 확인하는 범위 | 통과로 주장할 수 없는 것 |
|---|---|---|
| relationship_validation | 새 폐쇄형 스키마, 정확한 원본·catalog 해시, 인용, ID 전수 대응, 행·item 집계, 기존 판단·승인 관계 | 인용의 의미 적합성, 누락 없는 후보 추출 |
| policy_coverage | 검사 측에만 둔 source-bound AI 개발 기대표와 경로·묶음·상태·blocking 일치 | 사용자 의미 승인, 일반 자료에서의 정확도 |
| AI 의미 대조 / 사용자 최종 확인 | 원문 → 후보 → 결정·묶음 → 실제 표시와 이유의 적절성 | 로컬 fixture 성공만으로 실제 모델 판단을 승인 |

관계 failed이면 실패로 보존하고 인계하지 않는다. 필수 자료 부재, catalog_gaps, 관계 보류는 unavailable로 기록한다. 관계 passed라도 정책 failed/unavailable이면 채택된 record/report를 만들지 않는다. 실패 진단에는 원응답과 검사 결과를 남긴다. unavailable은 의미 오류 확정으로 세지 않지만 다음 묶음을 진행하는 근거로도 쓰지 않는다.

## 평가 조건과 반복 비교

고정 단위는 원본 입력·출력의 SHA-256/bytes, 후보 SHA-256, 검사 측 기대표 SHA-256, 프롬프트·rubric·policy·스키마 핀, 구현 버전이다. 조건이 바뀌면 별도 버전/평가로 나눈다. 후보 ID를 반복 중 재추출하거나 재번호화하지 않는다.

report/record를 넣은 비교 벡터는 실제 model_request의 SHA-256·bytes와 검사 측 기대표의 SHA-256·bytes도 조건으로 보존한다. model_request 해시는 정확한 프롬프트·rubric·policy·출력 스키마·원문·후보 본문 전체를 포함한다. 매 실행 경로와 context 파일 해시는 비교 조건에 넣지 않는다. 원 assessment만 넣으면 해당 조건은 null이며 결과 값만 비교하는 도구일 뿐 반복 평가의 동등 조건을 증명하지 않는다.

후속 실제 제어기의 반복 묶음 관문은 별도로 고정한 candidate 코드 스냅샷·실행 모델/설정·전송 경로의 동일성까지 요구해야 한다. 현재 로컬 비교 함수가 실행 환경 동일성을 증명하지 않는다. 이번 로컬 전체 검사에서는 candidate 코드의 전후 SHA 동일성을 기록한다.

기존 first_action, mandatory_method, proposal clarity, comparison intent, actual execution, purposes, boundary, uncertainty 상태·집계, provisional summary, 제한 승인·보고서 최종 확인 상태를 유지한다. 추가 비교 필드는 다음과 같다.

- 후보 결정: candidate_id, route, target, exclusion_code.
- item: 정렬 candidate_ids, relation, status, blocking, 정확한 인용 집합.
- other 존재·상위 집계·요약 포함·보고서 표시, catalog_gaps.
- 관계/정책 검사 상태와 자동 의미 증명의 한계를 별도 열로 표시.

정렬은 순서 차이만 정규화한다. 중복은 제거하지 않는다. reason 표현만 다른 것은 구조화 불일치로 세지 않지만, 이유가 상태와 다른 사실을 주장하면 AI 의미 대조에 별도 기록한다. assessment만 있을 때 실제 보고서나 검사 상태를 임의로 not_run/passed로 채우지 않는다.

성공한 분석·표시 사본은 decisions를 candidate_id 순으로, item의 ID·item 목록을 정렬하고, 인용을 document·pointer·quote 순으로 정렬한다. 기존 5차원→other 순서와 요약의 순서를 일치시킨다. 원응답 바이트·순서는 그대로 남기며 중복·누락·잘못된 값은 정렬로 고치지 않는다.

## 정상·오류 회귀 대응

| 기획 항목 | 로컬 검사 위치 / 관측 |
|---|---|
| OT01~03 고정 6쌍 | m07-other-workflow.test.mjs: 실제 저장 raw → 검사 → report/Markdown, 6개 작성 예시 |
| OT04 빈 목록·전부 제외 | m07-other-core.test.mjs: 명시적 빈 목록, 잘못된 전부 제외는 정책 실패 |
| OT05~07 반복 언급·다른 사실·순서 | core 및 workflow: 완전한 ID·인용 묶음, 서로 다른 사실의 병합 실패, 비교 순서·중복 |
| OT08~09 집계 | core: true > null > false, 미결을 false로 덮으면 실패 |
| OT10~16 ID·행·인용·해시 | core/boundaries: 누락·중복·없는 ID·잘못된 target·위조 인용·집계·요약 누락 차단 |
| OT17 필수 자료/검사 파일 | core/boundaries와 보존된 test-selection.test.mjs: 없음 unavailable/실행 전 차단, 잘못된 descriptor failed |
| OT18 다른 사실 병합 | core: 같은 pointer라도 별개 기대 item이면 고정 정책 실패 |
| OT19~22 기존 차원·승인·수행 | boundaries/core: 실물 동일성 전용 행, R3-B 미확정, 실행·변환·전역 승인 과장 차단 |
| OT23 기존 정상 경계 | core/boundaries + 기존 0.3 전체 회귀: manual/recheck/required/conflict/hold/revise |
| OT24 버전·핀 | boundaries/core/workflow: 0.3 raw를 0.4로 수용하지 않음, 해시 위조 차단, 명시적 승인 호환 연결 |
| OT25 catalog_gaps | core/workflow: raw·진단 보존, policy unavailable, 정상 report 채택 차단 |
| 추가 인계·표시 | workflow: 검사 재계산, 위조 인계 거절, 실제 Markdown 누락·개행 확인 |
| 공통 요청 준비 | boundaries: 로컬과 controller 준비 어댑터가 동일 모델 본문을 생성, 비전송 기대표 분리 |

행 수와 실행 테스트 수는 다르다. 테스트 개수·성공·실패·실행 코드 해시는 실제 test-runs 기록에서 보고한다. 작성 예시는 AI가 기대표를 바탕으로 만든 로컬 검증 입력이므로 모델 성능 측정 자료가 아니다.

## 승인과 R3-B 보존

기존 승인 0.3 자료는 바이트 그대로 읽고, 0.4 실행에서 정확한 원본 쌍에 대해서만 기존 제약을 적용한다. R1/R2-B에는 DEC-01·03, R3-B에는 DEC-01·02·03만 연결한다. R3-B는 undetermined / recognized / preparation_only 및 전용 open·blocking=false 행을 유지한다. 실물 동일성은 open·no_merge_no_delete 범위의 비차단이며 변환으로 해결하지 않는다.

C 3쌍, 새 other 판단, 나머지 기준·전체 M07·전체 출력의 사용자 최종 승인은 not_run이다. 후보·기대표의 작성 요청은 해당 의미 판정에 대한 사용자 승인과 다르다. 로컬 6개 작성 예시에서 제한 적용은 7개 관찰이며, 기존 실제 18개 평가의 21개 적용 관찰과 합치지 않는다.

## 후속 실제 평가의 조건 — 이번에는 실행하지 않음

현재 v04는 로컬 요청 준비·검사·인계 경로다. controller-v04/plan.mjs는 같은 pinned prompt/schema/catalog를 이용하는 준비 어댑터이며 전송·프로브·모델 실행 함수가 없다. 기존 v03 실제 실행기는 보존했다. 후속 실제 평가는 새 제어기 연결과 로컬·환경·전송 사전검사를 별도로 거쳐야 한다.

- 고정 6쌍 × 3회, 실제 18/18 유효, 자동 재시도 0, 원기록 전부 보존.
- 후보 결정·묶음까지 포함한 6/6 대상의 3회 구조화 일관성.
- 필수 기대표 대조 전부 통과, unavailable/미결을 성공으로 합산하지 않음.
- R3-B 3/3회 미확정·의도 인정·준비 상태·open 비차단 유지.
- 기존 제한 승인 21/21 적용 관찰과 승인 확대 0.
- AI 의미 대조와 사용자 최종 확인을 분리하고 후보 자체의 완전성 한계를 제시.

이전 실제 결과 18/18 유효·4/6 일관성은 그대로 보존한다. 후보 목록을 제공하는 새 조건의 평가를 이전 원문 중심 평가와 같은 성능 향상률로 계산하지 않는다. 전체 72건·제어 12개와 새 독립 자료 검증은 이번 작업에 포함하지 않는다.
