# Candidate 02 독립 코드품질 검토 — PASS

현재 후보에서 중요한 확정 회귀나 차단 사항을 발견하지 않았다. 승인 질문의 한정된 문법 보완은 규약8과 계획의 범위에 맞으며, 명세 검토에서 지적한 문서명 내부 `만` 경계 회귀도 해결되어 있다. 이 판정은 현재 코드와 개발 증거에 대한 품질 판정이다. 새 독립 평가나 전체 한국어 해석의 정확성을 보증하지 않는다.

## 직접 검토한 변경

`PLAN.md`, `EVIDENCE-CONTRACT.md`의 규약8, `IMPLEMENTATION.md`, `DEVELOPMENT.md`와 다음 파일을 직접 읽었다.

- `service/doc_service/approval_query.py`
- `service/doc_service/search_scope.py`의 원본 대비 변경 및 주변 질문·원문 경로
- `tests/test_approval_query.py`, `tests/test_approval_query_promoted.py`, `tests/test_approval_query_diagnostics.py`
- `approval_query_diagnostics.py`

Git 이력이 없는 작업이므로 이전 `2026-11-14-03` 원본과 실제 파일 diff·SHA256을 비교했다. `review.json`의 `reviewed_source_sha256`은 `protected_code_files()`가 열거하는 **72개 전체 경로의 현재 정확한 맵**이다. 모든 72개 파일을 새로 설계 검토했다는 의미는 아니며, 직접 검토한 변경과 보존 확인 범위는 위와 같다.

## 품질 판단

| 점검 항목 | 판단과 근거 |
| --- | --- |
| 질문과 원문 상태의 책임 분리 | 새 문법 모듈은 질문 전용이며 이름·문서 ID·정답·점수 의존성이 없다. 기존 파일에서 바뀐 함수는 `question_state`, `query_scope`뿐이다. `state_expressions`, `asserted_state`와 원문 보고 문법은 원본과 같다. |
| 제한된 정규식 경계 | 새 `만`/`만을` 뒤에는 공백/끝 경계를 요구한다. `자료만족`, `자료만들기`, `회의록만들기`는 업무명으로 보존되며 다른 업무의 승인 근거가 선택되지 않는다. 실제 `자료만.`, `회의록만을`과 `에 관한` 문서 경계도 동작한다. |
| 기존 대상 선택 보존 | 기존 `consumed_governor or neutral_prefix` 경로가 유지된다. 받은/승인된/미승인인/받지 못한과 중립 접두부, 앞의 별도 주어, 명칭 속 시행을 대조했다. 독립 두 요청은 모호함을 유지한다. |
| 부정·이유 문의 | 승인 취득 실패는 `not_approved` 필터이며, 완성된 승인 관형어 직후 이유·까닭·사유는 inquiry와 요구 상태 없음이다. 이름 `사유서`와 승인 자료 내부의 별도 지연 이유는 긍정 필터를 유지한다. |
| 인용 상태와 조건 충족 분리 | 같은 미승인 인용은 긍정·부정·이유 질문에서 모두 `state=observed_state=not_approved`이다. fit만 각각 contradicted/supported/unknown으로 달라진다. 가정·예정·미확인 원문은 uncertain/unknown으로 남는다. |
| 기존 회귀·평가기준 보존 | 원래 34개 시험 파일은 명시된 fixture 경로·합성 개수 이관만 적용한 바이트와 일치한다. 기존 765개 ID는 모두 유지되고 추가 ID는 정확히 28개다. 점수식·완료 범위·공식 업무/상태/범위/조건 검사 정의는 원본과 같다. |
| 저장진단의 분리 | helper는 저장 결과만 읽고 표준 라이브러리만 import한다. 기존 other 라벨, 공식 감사 원출력, 업무·관찰 상태·fit·순위를 분리하며 검색·서비스·점수 함수를 호출하지 않는다. |

소규모 문법 모듈은 현재 목적에 맞는 크기이며, 변경된 정규식에서 새 무제한 중첩 반복이나 불필요한 외부 의존성은 확인되지 않았다. 새 시험은 함수 이름만 확인하는 방식이 아니라 대상 추출, 다른 업무 배제, 실제 인용 상태와 fit의 연결 결과를 검사한다.

## 확인한 실행·보존 근거

검토자가 실행한 `verify_quality.py`의 소스·증거 점검 **16개가 통과**했다. 보호 72개 현재 해시는 candidate02 before/after 및 spec-review-02의 맵과 같고, 개발 실행의 코드 snapshot/manifest와도 해당 경로별로 일치한다. 전체 시험 result/stdout의 SHA256도 candidate02 기록과 같다.

검토자가 원본과 현재 후보를 **분리된 Python 프로세스에서 각각 25개**의 작은 질문·근거 사례로 대조했다. 모든 현재 기대 및 원본 호환 대조를 충족했고, 보조 파일 보존을 포함한 `probe_quality.py` 점검 **26개가 통과**했다. 실행은 지정된 이전 venv의 `-B -X utf8`, `PYTHONDONTWRITEBYTECODE=1`로 수행했다. 서비스 검색·점수·전체 시험은 재실행하지 않았다.

저장된 실제 결과와 로그는 baseline 765/765, 최종 전체 793/793, 서비스 회귀 61/61, 신규 GREEN03 28/28을 기록한다. 이는 보존된 실행 증거를 검증한 것이며, 이번 검토에서 전체 시험을 새로 돌렸다는 주장은 아니다. 검토 상세는 `verification-evidence.json`과 `probe-evidence.json`에 남겼다.

## 전체 시험 재현에 필요한 보조 파일

첫 후보의 791개와 최종 후보의 793개에는 저장진단 helper를 읽는 시험 3개도 포함된다. `approval_query_diagnostics.py`는 공식 검색/감사 실행에 쓰이지 않으므로 보호 72개와 개발 `code-snapshot`에는 포함되지 않는다. **snapshot만으로 이 3개 시험을 재현할 수는 없다.**

이 한계에 대해 root가 `reports/test-support-source-manifest.json`과 `reports/test-support/approval_query_diagnostics.py`를 별도로 보존했다. 검토자는 현재 helper·보조 복사본·GREEN03 owned-files 선행 해시가 모두 `8f2341dc3669dd44df37bfa2935e6dda844915af0233b8a21aae7bd1e511040f`로 같은 것을 확인했다. GREEN02 선행 기록에도 같은 helper 해시가 있으며, 새 보조 manifest의 GREEN03 기록 해시와 바이트 크기도 일치한다.

따라서 전체 실행 폴더를 사용하거나, 필요한 fixture와 함께 snapshot을 복원한 루트에 이 동일 helper를 추가하면 해당 의존 파일을 확보할 수 있다. 공식 평가 정의나 보호 소스 목록을 변경한 보완은 아니다. 실제 최종 루트의 시험 증거에서 추가 오류를 발견하지 않았으며, 이 보존 보완 때문에 전체 시험을 다시 실행할 필요는 확인되지 않았다.

## 한계와 최종 판정

`자료만족도`에서 기존 일반 조사 처리 때문에 `도`가 제거되거나 대상 끝이 짧아지는 동작은 이전 원본에도 있다. 이번 새 `만` 경계 회귀와 구별하여 잔여 한계로 남긴다. 전체 한국어 형태소, 임의 승인 표현, 완료 보고·일반 시점·범위·무정답 정책과 실제 이유 설명 충족은 이 검토의 완료 범위가 아니다. 이유 inquiry 보완만으로 원문 상태 정확성이나 올바른 근거의 전체 회수도 보증하지 않는다.

새 `holdout` 및 `source-staging` 내용은 읽지 않았다. 코드·정답·기존 시험·원출력도 수정하지 않았다. 검토 산출물과 읽기 전용 점검 도구만 새로 작성했다.

**판정: PASS. `known_blockers=[]`, 현재 actionable findings 없음.** `reports/code-final-review.json`은 이 검토 JSON과 동일한 판정·소스 맵을 가진다.

**WRITE-STOP:** 최종 확인 후 이 품질 검토 산출물의 추가 작성을 중지한다.
