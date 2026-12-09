# 승인 질문 읽기 전용 원인 조사

2026-11-18, 독립 구현자. 조사 입력은 이전 회차 `2026-11-14-03`의 코드와 개발 자료로 전환된 이전 holdout뿐이다. 새 holdout 및 source-staging은 읽지 않았다. RELEASE 전 production/test 파일을 생성하거나 변경하지 않았다.

## 재현과 데이터 흐름

`question_focus → question_state → query_scope → query_constraints → target_evidence`의 실제 함수를 이전 환경 Python에서 실행했다. 전체 재현 값과 소스 해시는 `baseline-reproduction.json`, 기존 구문 대조는 `baseline-contrasts.json`에 보존했다. 이는 기준 전체 시험이나 수정 후 시험 결과가 아니다.

| 개발 질문 | 관찰된 실패 | 직접 원인 |
|---|---|---|
| AJ056 | 실제 업무 대신 `['시행']`; 다른 업무의 승인도 supported | `query_scope`의 승인 관형 구문이 `얻은`을 지원하지 않아 뒤 업무 선택 분기에 진입하지 않음 |
| AJ070 | 실제 업무 대신 `['시행']`; 다른 업무의 승인도 supported | 같은 관형 구문이 `내려진`을 지원하지 않음 |
| AJ055 | `approved`로 읽어 실제 `not_approved` 원문을 contradicted로 판정 | `NEGATIVE_STATE`의 승인 부정 동사에 `얻지`가 없음 |
| AJ028 | 이유 문의가 `approved` filter | `INQUIRY`가 이유 구문을 지원하지 않으며, `처음`이 승인 토큰과 `받지 못한` 사이에 있어 기존 부정 인접 규칙에도 맞지 않음 |
| AJ057 | 까닭 문의가 `approved` filter | 까닭 구문 미지원과 `거절된` 부정 관형 표현 미지원 |

AJ056은 동사만 `받은`으로 바꾼 대조에서도 `전환에 관한 자료만 찾아 주세요`가 target에 유입됐다. 따라서 동사 추가만으로는 실제 요청이 해결되지 않는다. 승인 관형절 뒤의 `업무에 관한 자료만`은 주제 연결과 문서 한정의 경계를 함께 읽어야 한다. 이는 업무 이름 목록을 추가할 문제가 아니다.

## 보존해야 할 경계

- 기존 `consumed_governor or neutral_prefix` 조건은 유지해야 한다. `최종 승인된 ...`의 중립 접두부와 별도의 명시적 주어를 구별한다.
- `시행`은 `푸른 시행 기록함 이관` 같은 명칭 안에서 보존한다. 새 관형 표현이 완전히 성립할 때만 별도의 시행 승인 수식을 소비한다.
- 이유 조회는 질문의 `state_requirement=None`, `question_mode=inquiry`로 표현한다. 원문에 실제로 기록된 미승인 관찰은 `observed_state=not_approved`로 남고 질문 조건 fit은 unknown이어야 한다.
- AJ028/AJ057의 기존 `question_form=other`는 개발 정답의 분류이며 자동검사기 라벨을 바꿀 근거가 아니다. 본 조사는 정답·지표·감사 도구를 변경하지 않는다.
- `state_expressions`와 `asserted_state`는 질문과 원문이 공유한다. 이유 문법을 공유 INQUIRY에 무조건 추가하면 이유가 적힌 실제 원문의 단정까지 문의로 바뀔 수 있다. 질문 경로에서만 한정한 구문 해석을 적용하는 편이 안전하다.

## 다음 TDD 범위

RELEASE 후 신규 시험부터 작성해 위 다섯 질문과 새로운 업무 이름의 구조 대조를 RED로 재현한다. 승인 관형어·부정·이유 문의의 한정 문법과 `query_scope` 경계만 수정한다. 정상 받은/승인된/미승인, 중립 접두부, 날짜+시행 접두부, 명칭 안 시행, 별도 주어, 독립 요청, 자료 안 별도 이유 조회, 가정·예정·미확인 원문의 uncertain 상태를 대조한다. 완료 보고·일반 날짜·범위·무정답·순위 점수와 기존 시험 기대값은 수정하지 않는다.
