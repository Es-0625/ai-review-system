### 13.16. 개정 0.7: 정확한 표시 형식과 실제 검증 결과 전달

프롬프트 0.7/출력 스키마 0.4다. 13.15절은 0.6 당시 규약과 실패를 그대로 보존한다. 분류·선택 이유·준비 조건·시간·검색 수치·충돌 규칙과 A/B 사례 context_version 4는 유지한다. [공통 계약](../../PUBLICATION.md#omitted-evidence), [전달 지침](../../PUBLICATION.md#omitted-evidence), [설계·계획](../../PUBLICATION.md#omitted-evidence)에 현재 정의를 기록한다.

표시 형식은 `quality_metric.display_templates`의 두 정확한 문자열로 정의한다. 계산 가능은 `{source_ref}/{arm}: {numerator}/{denominator} tasks; rate={rate_fixed} ratio`, 계산 불가는 `{source_ref}/{arm}: not_calculable ({reason_code})`다. JSON 따옴표 안의 문자만 템플릿이며 설명문 구두점을 붙이지 않는다. 끝 마침표·앞뒤 공백·줄바꿈을 허용하지 않는다. rate_fixed는 원문 분자/분모를 소수 여섯 자리로 반올림한 문자열이고 끝의 0을 유지한다. 렌더러도 이 계약을 읽어 치환하며, 모델 출력의 표시를 사후 보정하지 않는다.

전달 순서는 검토 원본 수신 → 실제 reviews 검사 → 검증 보고서 생성 → 원본과 보고서의 조정 입력 전달 → 취합 작성 → 최종 검사다. `review_validation`에는 보고서와 보고서 본문의 SHA-256을 넣는다. 보고서는 계획·검토의 상태·오류·공통 검사와 23개 원본/입력/설정 파일 해시를 담는다. 보고서 해시는 객체 키를 재귀적으로 정렬하고 배열 순서를 유지한 JSON의 UTF-8 바이트에서 계산한다. 최종 검사는 같은 원본으로 다시 계산한 검사 결과 및 파일 해시와 전달된 보고서를 대조한다. 단지 보고서 자체의 해시가 맞다는 이유만으로 신뢰하지 않는다.

취합은 다음 `validation_receipt`를 필수로 출력한다.

| 필드 | 의미 |
|---|---|
| source / scope | review_validation / plan_and_reviews 고정 |
| report_sha256 | 전달된 보고서의 해시. 보고서 미제공이면 null |
| status | 실제 보고서의 passed 또는 failed. 미제공은 unavailable |
| valid_result_refs / invalid_result_refs | 실제 검사에서 구분한 결과 ID를 보고서 순서대로 기록 |
| errors | 계획 오류 → 검토별 오류 → false인 공통 검사 순서의 정확한 오류 목록 |
| summary_status | not_yet_validated 고정. 작성 중인 취합 자체의 사후 검사를 미리 통과했다고 주장할 수 없음 |

`extensions.validation`·`extensions.format_validation`은 금지한다. 조정의 자체 해석이 공식 검사 결과를 대체하지 않도록 확인 필드를 한 곳에 둔다. 검증 보고서가 failed/unavailable이면 진행·구현 준비 true를 허용하지 않는다. 필수 결과가 무효면 기존 규칙대로 coverage를 형식 오류/null/미검토로 남기고 부분 검토로 처리하며, 그 결과를 충족 판단의 result_refs로 채택하지 않는다. 보고서 원본은 그대로 보존한다. 정상 결과에 대한 기존 준비 조건의 정의는 바꾸지 않는다.

자동 검사 범위는 지원된 수치·형식·참조·확인 필드와 전달 일치다. 자유 서술의 모든 주장과 원천 사실의 진실성은 별도 의미 검토 대상이다. malformed 원본을 복구해 계속 실행하는 일반 런너, 선택적 역할 전체 지원, 제3 사례와 실제 구현은 이번 범위 밖이다. 개발 시험과 실제 A/B 실행의 결과는 21절에 구분한다.


