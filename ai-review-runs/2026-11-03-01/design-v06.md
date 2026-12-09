# 개정 0.6 설계와 실행 계획

작성일: 2026-11-03, Asia/Seoul. 사용자가 제시한 설계·구현·시험·실제 에이전트 실행·문서 갱신을 현재 세션에서 수행한다. 실행은 A·B 각각 한 번으로 제한하며 제3 사례는 준비 목록만 남긴다.

## 목표와 선택

0.5의 2A C1-F03은 E2-A 현재 방식 정답을 58개 대신 56개로 기록했다. 기존 검증기는 시간 산술만 검사하므로 자연어 수치 오류를 통과시켰다. 원문 성공 마스크→구조화 계산→검증→표시 문장 순으로 연결한다. 모든 자연어 숫자를 해석하는 방식은 요청 범위 밖이고, 또 다른 LLM의 동의만으로 수치를 검증하는 방식은 계산 정확성을 보장하지 않으므로 사용하지 않는다.

검색 정답·과제 수·정답률만 대상으로 한다. 분류·준비 조건·선택 이유·시간 규칙은 유지한다. 프롬프트 0.6, 필수 출력 필드 추가로 schema_version 0.3. 사례 packet은 0.5의 context_version 4를 포함해 그대로 보존한다.

## 수치 계약

- 모든 검토와 취합에 quality_calculations 및 quality_conflicts를 필수로 둔다. 계획은 기존 구조를 유지한다. 필수 계산의 중복은 여섯 검토가 어느 역할에서든 자유롭게 수치를 적던 누락을 막기 위한 이번 실험의 고정 범위다.
- E2-A는 current/rule/candidate 성공 마스크, E2-B가 있으면 candidate_success_mask를 독립 계산한다. 기대 정답 수는 계약에 하드코딩하지 않는다.
- 분모는 유일한 task_ids의 전체 개수, 분자는 같은 길이의 0/1 마스크에서 1 개수, 정답률은 분자/분모다. 제외·가중치·소수 분모는 지원하지 않는다.
- 항목의 필드는 metric_id, source_ref, arm, population_ref, method, numerator_unit, denominator_unit, rate_unit, status, numerator, denominator, rate, reason_code, reason, display다.
- status=calculated이면 정수 분자·양의 정수 분모, 0–1 정답률, reason_code/reason=null이다. 정답률 허용 절대 오차는 1e-9다. status=not_calculable이면 세 수치는 모두 null, 원문 문제에 맞는 reason_code와 설명을 쓴다. 계산 불가는 출력 오류와 별도 input_issues로 기록한다.
- 지원하지 않는 근거 참조·중복/누락 계산·잘못된 계산값·단위·방법은 출력 검증 오류다. 필요한 근거가 없거나 과제/마스크가 빠짐·잘못됨·길이가 안 맞으면 계산 불가이며 0으로 대체하지 않는다.
- display는 `E2-A/current: 58/72 tasks; rate=0.805556 ratio` 같은 고정 렌더링이다. 검증기는 원문에서 계산한 결과로 이 문자열까지 대조한다. 계산 불가 표시는 `E2-A/current: not_calculable (missing_mask)` 형식이다.
- 다른 설명에서는 `[quality:E2-A/current]` 참조를 사용하고 검색 정답·분모·정답률 숫자를 재기입하지 않도록 지시한다. 참조 문법/존재는 자동 검사하지만 참조 없는 자유 서술의 뜻이나 모든 숫자를 자동 검증하지 않는다. 실험 뒤 별도 의미 검토로 이 위험을 확인한다. legacy 오류는 원본을 보존하고 같은 잘못된 수치의 0.6 구조화 재현 표본에서 검출한다.
- 동일 identity와 과제 집합의 같은 arm에서 과제별 판정이 다르면 quality_conflicts에 두 source_refs, arm, comparison, status=unresolved를 기록한다. 각 계산을 유지하며 어느 기록도 정답으로 선택하지 않는다. 다른 조건의 기록은 자동으로 같은 충돌로 분류하지 않는다. 실제 근거의 진실성이나 충돌 해소는 자동 산술의 책임이 아니다.
- 충돌 목록은 계산 목록에서 첫 인덱스 i, 둘째 인덱스 j(i<j)를 각각 오름차순으로 열거한 쌍 중 충돌만 남긴 순서다. source_refs도 해당 쌍의 source_specs 순서를 따른다. 이 순서 검사는 프롬프트에도 명시한다.

## 구성과 수행 순서

이 폴더 안에서만 새 실험 자료를 작성하며 주 문서에는 최신 규약·결과 절을 추가한다. 이전 01–06 폴더와 원본 응답을 보존한다. Git 저장소가 아니므로 커밋/워크트리를 만들지 않는다.

- [x] 기존 주 문서·0.5 규약·오류 원본과 검증 경로 확인.
- [x] 수치 계약·단위·실패 상태·검증 한계 정의.
- [x] protocol-v06.json에 새 정의를 추가하고 기존 의미 계약 보존 대조.
- [x] quality-checks.test.mjs에 실제 오류와 정상·부정·충돌·계산 불가 시험을 먼저 작성하고 실패 기록 저장.
- [x] quality-checks.mjs 구현, 정상/부정 시험 및 기존 131개 회귀 검사.
- [x] build-run.py·format-checks·stage-validator를 같은 계약에 연결하고 개발 fixture로 전체 전달 검사.
- [x] 원본·입력·코드 해시 기록, 독립 검토 후 규약 동결.
- [x] 새 조정 계획 2 → 새 독립 검토 12 → 새 취합 2, 총 16개 실제 출력 수신. 원본 보정/보완 재시도 없음.
- [x] 자동 산술/구조 검사와 판단·자유 서술의 의미 검토를 구분해 결과 집계.
- [x] README·주 문서·남은 보완점·제3 사례 준비 목록 갱신, 링크/기존 파일/원본 보존 검사.

주요 파일: protocol-v06.json(공통 계약), quality-checks.mjs(수치 재계산·표시·충돌·참조), quality-checks.test.mjs(개발 시험), format-checks.mjs(출력 구조), protocol-checks.mjs(기존 시간·선택 이유), stage-validator.mjs(연결), build-run.py(단계 입력), case-a 및 case-b(실험), README.md(결과).

검증 명령은 이 폴더에서 `node --test *.test.mjs`, `node case-a/validate-run.mjs all`, `node case-b/validate-run.mjs all`이다. 실제 실행 전후 입력·응답 전달과 해시를 별도 확인한다. 생성되는 검토·취합 입력은 동결된 작성기와 실제 원본으로만 만든다.

## 사전 기대와 한계

기존 A/B의 대상은 product_service+technical_ai_system, A는 C1–C6 충족/진행, B는 C1·C4·C5 충족 및 C2·C3·C6 근거 부족/추가 검증을 기대한다. 두 사례의 검증 계획 준비는 true, 구현 준비는 false다. 이는 시험 대조 기준이며 에이전트 입력에 기대 답을 주입하지 않는다. 정답 마스크에서 A 현재 58/72·규칙 64/72·후보 70/72, B 별도 후보 45/72가 나온다. 수치 정답 역시 계산 코드/모델 입력의 상수 답안으로 넣지 않는다.

각 한 번은 기능 재확인이고 일관성/통계적 신뢰도 실험이 아니다. 가상 관측을 실제 수요·성능·보안 증거로 해석하지 않는다. 제3 사례의 실제 구성·실행과 서비스 구현은 이번에 하지 않는다.
