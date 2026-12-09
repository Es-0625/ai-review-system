# F01-RULES-0.6 연결 범위

2026-11-29 · Asia/Seoul. 후보 `N02-F01-0.5`, 프롬프트 `F01-PROMPT-0.6`, 입출력 규약 `F01-CONTRACT-0.3`. 승인된 [C03 기획 0.3](../../../../ai-review-planning/2026-11-29-c03-plan-v03/README.md)을 새 v05 폴더에 적용한 로컬 변경이다. 이전 규칙·과거 결과는 소급 수정하지 않는다.

[공통 JSON](../../../../PUBLICATION.md#omitted-evidence)은 v05의 지원 범위, 요약 보존, 여섯 완료 정의와 기존 completion_rules를 그대로 갖고 R10–R14 다섯 문구와 교육용 가상 예시 네 개를 추가한다. 예시는 input, interpretation, c03, next_question의 네 필드이며 모델 입출력 필드가 아니다. [규칙 모듈](../../../../ai-review-implementations/2026-12-06-n05-m07-s06-latency-v01/candidate/vendor/f01/rules.mjs)의 렌더 결과가 [실제 대상 프롬프트](../../../../PUBLICATION.md#omitted-evidence)와 [실제 평가자 지침](../../../../PUBLICATION.md#omitted-evidence)에 각각 정확히 한 번 들어간다.

V06은 criterion.result=met에서만 공유 최소 조건을 검사한다. 기존 C03 필수 배열과 자체 open blocking 참조 금지를 유지한다. 추가로 open blocking 항목의 affects가 expected_result/done_criteria를 가리키거나 summary_ids가 그 두 필드의 실제 항목 ID를 가리키면, C03.unknown_ids가 빠져 있어도 해당 criterion·unknown ID를 명시해 실패시킨다. goal/scope 선택만의 항목, 간접 depends_on, 비차단 사실, resolved 항목으로 확대하지 않는다. V02/V03/V05/V07, runtime의 중단·권한·예산 조건도 독립적으로 유지한다.

이 검사는 출력이 선언한 직접 관계만 확인한다. 내용상 충분성, 원문과 무관한 Ref, 숨기거나 잘못 분류한 미확인, 불필요한 질문은 자동 증명하지 않는다. 자연어 분류용 정규식·문장 길이·키워드 규칙을 추가하지 않았다. [의미 대조 기준](../../../../PUBLICATION.md#omitted-evidence)의 M02/M05/M06/M07에서 원문과 실제 결과를 따로 판단한다. 출력 형식 M01–M08과 user_final_status=not_run, 고유 출력·원인별 집계의 구분을 유지한다.

[기대 비교기](../../../../PUBLICATION.md#omitted-evidence)는 변경하지 않았다. 정확한 not_met/undetermined 구별, must_not_met의 두 비충족 상태 허용, 관측 불일치 failed와 정의/출력 오류 unavailable의 분리를 기존 시험으로 확인한다. [재생 계획](../../../../ai-review-implementations/2026-12-01-f01-resume-v02/data/replay-plan.json)은 새 후보와 날짜만 갱신하고 12개 입력·private 파일과 36회 schedule의 의미를 보존한다. 승인 상태는 not_authorized/local_validation_only다.

미래 실행의 requiredFrozenPaths는 실제 로드하는 `RULES_FILE`을 공유하여 v06을 포함한다. 옛 v05 파일로 대신할 수 없다. 로컬 시험의 동결 목록 검사는 실제 동결·환경 준비·모델 실행 승인이 아니다. 실제 동결 파일과 live preflight 파일을 생성하지 않았다. 모델 평가, 실제 상태 채택·사용자 전달·후속 실행은 이번 범위에 포함하지 않는다.
