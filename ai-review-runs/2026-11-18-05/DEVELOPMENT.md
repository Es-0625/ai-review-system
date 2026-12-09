# 개발·검증 기록

이번 변경은 `service/doc_service/body_approval.py`, `service/doc_service/search_intent.py`와 `tests/test_approval_operation.py`18개 시험이다. 기존871개 시험 ID·의미 기대값, 검색 점수식·완료 범위·공식 의미 검사 소스는 유지했다. [이관 검증](../../PUBLICATION.md#omitted-evidence) · [최종 변경 경계](../../PUBLICATION.md#omitted-evidence).

| 실행 | 검색 시험 | 서비스 시험 | 개발 비교 | 독립 검토 |
| --- | ---: | ---: | --- | --- |
| 수정 전 기준 | 871/871 | — | 직전04 평가 그대로 개발용 복사 | 기존42개 시험 파일 의미 유지 |
| 후보01 | 883/883 | 61/61 | dev-01 | 명세 통과 후 품질 실패 |
| 후보02 | 889/889 | 61/61 | dev-02 | 명세·품질 통과 |

개발 비교는 두 후보 모두 본문37/60·52/60, 기존46/60·56/60, 개선48/60·57/60(첫 정답·상위3개)이다. 원래 질문72개와 기준 검색 원응답144개는 동일하며 AR009 근거 제외와 AR071 원문 회수만 성공으로 구분했다. [두 실제 사례 전후](../../PUBLICATION.md#omitted-evidence) · [수정 전 진단](../../PUBLICATION.md#omitted-evidence) · [최종 진단](../../PUBLICATION.md#omitted-evidence).

첫 RED에서는 누락 인용에 직접 접근한 검사 오류1건을 수정해 실제 의미 실패를 드러냈다. 다음 탐색에서는 EX011의 목록 인용과 실제 전체 문장 구간을 동일시한 검사 기대를 정정했고, 업무명 내부 소유격을 잘못 나누던 실제 구현 오류도 보완했다. 실패와 당시 소스는 [시도별 스냅샷](../../PUBLICATION.md#omitted-evidence)에 남아 있다. [초기 RED](../../PUBLICATION.md#omitted-evidence) · [초기 GREEN](../../PUBLICATION.md#omitted-evidence) · [품질 회귀 RED](../../PUBLICATION.md#omitted-evidence) · [최종 GREEN](../../PUBLICATION.md#omitted-evidence). 시험 메서드 수와 실패한 부분 대조 수를 혼동하지 않는다.

[품질 실패01](reports/quality-review-01/review.md)의 의문문·사용 허가 회귀를 수정하기 전에 [후보01 원본87개](../../PUBLICATION.md#omitted-evidence)를 보존했다. [명세02](reports/spec-review-02/review.md) · [품질02](reports/quality-review-02/review.md) · [최종 코드 검토](../../PUBLICATION.md#omitted-evidence)에 전체 원기대·미일치·판정 근거를 기록했다. 원래부터 미지원인 사용이 문형2건은 회귀 복구와 별도로 남겼다.

시험 의존성8개는 실제 후보02 실행 전후 해시를 비교해 [별도 사본](../../PUBLICATION.md#omitted-evidence)으로 보존했다. 이관 중 셸/조회 명령 오류3건은 이관 기록에, 문서 생성 도구의 실행 전 구문 오류1건은 [문서 도구 초안](../../PUBLICATION.md#omitted-evidence)에 보존했다. 어느 것도 실패한 검색 평가를 성공으로 대체한 기록이 아니다. 모든 새 평가 결과는 최초 입력과 코드 고정 후1회 실행에서 나왔다.
