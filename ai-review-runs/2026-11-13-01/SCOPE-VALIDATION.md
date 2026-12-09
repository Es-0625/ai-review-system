# 범위·조건 검사 구현 기록

**전체 진행상황:** 서비스 관찰/조건 분리와 오프라인 검사 구현·독립 검토·새 평가를 완료했다. 실제 결과와 최종 감사·납품 확인 상태는 README에 기록한다.

`scope_validation.py`는 서비스 모듈을 가져오지 않고 독립 주석에 따라 범위·조건을 대조한다. `evidence_validation.py`는 관찰 상태, 호환 state 별칭, 인용 범위, 요청 범위, 각 인용의 조건 판정과 문서별 조건 집계를 따로 기록한다. 세 채널의 같은 인용+범위는 합치되 다른 선언이나 다른 범위를 버리지 않는다. scope가 검증되지 않으면 완료 조건 판정도 unavailable이며 문서 조건 집계에 성공으로 넘기지 않는다.

이 검사는 사용된 인용의 판정과 집계를 확인한다. 문서에서 놓친 근거를 모두 찾아내거나 질문 전체·시점·문서 종류를 증명하지 않는다. 근거가 없거나 주석이 부족하면 unavailable이고 별도로 근거 미사용을 보고한다. 문자열 scope의 expression은 원문을 확인하며 수량/단위/부분 이름을 다른 문장으로 채우지 않는다.

## 실패와 수정 기록

| 기록 | 결과 | 의미 |
| --- | --- | --- |
| requirement-red-01 → green-01 | 0/18 → 18/18 | 신규 범위·조건 검사 부재에서 구현 |
| requirement-red-02 → green-02 | 18/22 → 21/22 | 기존 근거 검사에 새 범위 통합; 남은 실패는 fixture가 질문에 없는 expression을 사용해 invalid가 올바른 판정이었음 |
| requirement-red-03 → green-03 | 22/25 → 25/25 | fixture를 실제 질문 표현으로 정정하고 빈 범위·불명확 숫자·수량 없는 전체 요청의 반례3개 구현 |
| requirement-red-04 → green-04 | 25/27 → 27/27 | 문서의 requirement_fit 집계와 근거 미사용을 검사 |
| requirement-green-05 | 27/27 | 새 requirement_fit 근거 채널도 중복/불일치 검사에 포함 |
| requirement-review-red-01 → green-01 | 27/28 → 28/28 | 독립 검토 S1: 요청이 상위 total10을 명시할 때 part4만으로 같은 집합이라고 가정하지 않음 |
| requirement-review-red-02 → green-02 | 28/29 → 29/29 | 독립 검토 S2: 원문 밖 scope expression이 조건·집계 성공으로 넘어가는 경로 차단 |
| requirement-review-red-03 → green-03 | 29/31 → 31/31 | 독립 검토 S3: 범위 제약 없음과 명시했으나 미해결인 범위를 구분 |
| requirement-quality-red-01 → green-01 | 31/33 → 33/33 | 독립 품질 검토 Q1: 같은 인용·범위가 여러 출력 채널에 반복되어도 각 expression의 원문 연결을 모두 검사하여 한 채널의 잘못된 표현이 가려지지 않음 |

모든 실패·중간 결과를 새 폴더에 보존했다. 서비스 개발 시험과 검사기 작업이 병행되어 scope-full-01은 통합 중인 검사기의4개 실패를 포함한다. 담당 서비스/시험만 성공했다는 기록과 전체 결과를 구분하며 원출력을 고치지 않았다.

개발 주석 작성자가 읽은 최초 규약은 [해시가 일치하는 사본](reports/contract-at-dev-annotation.md)에 남겼다. 이후 빈 범위와 명시 미해결 범위, 상위 전체 수량의 누락 조건을 명확히 했다. 개발 완료 질문18개의 unspecified6개에는 모두 명시 수량이 있어 이 명확화로 주석·질문·정답을 바꾸지 않았다. 비완료54개의 기본 scope는 범위 판정 대상이 아니다.

## 검사 결과를 읽는 법

- `polarity_counts`: 인용 자체 상태와 같은 속성·확인된 범위 참조의 대조. 범위가 틀리면 unavailable이 늘 수 있으므로 단순 성공률만 비교하지 않는다.
- `scope_counts`: 인용 범위가 독립 참조와 일치하는지. 승인에는 not_applicable.
- `requested_scope_status_counts`: 완료 질문의 실제 요청 범위 추출을 독립 주석과 대조.
- `requirement_fit_counts`: 확인된 인용과 범위가 질문 조건을 지지/반박/미결정하는지 검사.
- `requirement_summary_counts`: 검증된 사용 인용의 조건 판정을 문서 단위로 합친 결과. 사용 인용 자체가 없거나 하나라도 검증할 수 없으면 unavailable.
- `state_alias_counts`: state와 observed_state의 표시 일치. 별칭 일치는 원문 사실의 정답을 뜻하지 않는다.

기존 업무·근거 미사용·성격/방향·순위 지표도 유지한다. 새 scope 기준으로 묶음 단위가 인용+범위가 되었으므로 서로 다른 범위를 같은 인용 하나로 세던 이전 집계와 그대로 합산하지 않는다.
