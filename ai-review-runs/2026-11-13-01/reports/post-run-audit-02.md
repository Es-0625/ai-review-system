# 저장 원결과 독립 감사

**감사 통과**. 서비스·검색·점수 함수 호출은 모두 0회다. 감사 통과는 원결과·원장·참조 계산의 일치를 뜻하며 의미 정확성의 보증은 아니다.

감사 실행 이력:

- 01차: 15,409개 검사 후 실패. 실패 유형: audit_harness_exception, authorship, input_normalization. 원본 보고서·스크립트·로그는 reports/post-run-audit.json 등에 그대로 남겼다.

첫 감사는 이전 QA 파일명·dataset 포장·해시 키를 새 QA 형식에 적용한 감사 도구 오류로 중단됐다. 수정판은 실제 raw_files/reviewed_files, candidate_judgments/task_reviews, 문서 인용형 메타데이터 기록을 동일한 출처·정답·변경 보존 조건으로 연결했다. 검색·범위·조건 판정 산식은 최초 감사 코드와 AST(구문 트리)로 동일함을 확인했다. 저장 결과를 다시 읽은 감사 횟수와 세 방식 각 한 번의 검색 실험을 구별한다.

| 방식 | Hit@1 | Hit@3 | MRR | 무정답 오탐 | 실행 실패 |
| --- | ---: | ---: | ---: | ---: | ---: |
| body | 49/60 | 60/60 | 0.905556 | 12/12 | 0 |
| metadata | 45/60 | 60/60 | 0.861111 | 12/12 | 0 |
| improved | 54/60 | 58/60 | 0.941667 | 12/12 | 0 |

새 평가 36문서·72질문·216검색 원응답을 대조했다. 기존 메타데이터 대비 Hit@1 개선 12건, 악화 3건이다. 실패 응답도 분모에 포함했다.

| 검사 축 | 독립 재계산 집계 |
| --- | --- |
| focus_status_counts | `{"unresolved": 23, "matched": 24, "wrong_target": 1}` |
| used_evidence_counts | `{"correct_target": 2, "wrong_target": 0, "mixed_targets": 0, "unannotated": 0, "not_in_source": 0, "malformed": 0}` |
| polarity_counts | `{"matched": 1, "mismatched": 1, "attribute_mismatch": 0, "conflicting_reference": 0, "unavailable": 0, "missing": 0, "invalid": 0}` |
| requested_scope_status_counts | `{"not_applicable": 16, "mismatched": 30, "matched": 2}` |
| scope_counts | `{"matched": 1, "mismatched": 0, "conflicting_reference": 0, "unavailable": 0, "missing": 0, "invalid": 0, "not_applicable": 1}` |
| requirement_fit_counts | `{"matched": 1, "mismatched": 1, "conflicting_reference": 0, "unavailable": 0, "missing": 0, "invalid": 0, "not_applicable": 0}` |
| requirement_summary_counts | `{"matched": 1, "mismatched": 1, "conflicting_reference": 0, "unavailable": 574, "missing": 0, "invalid": 0, "not_applicable": 0}` |
| state_alias_counts | `{"matched": 2, "mismatched": 0, "not_applicable": 0}` |

관찰 채널 4건에서 의미상 중복 2건을 제거했다. 제거 전 모든 scope expression을 확인했으며, 원채널 범위 표현 위반 0건·state 별칭 불일치 0건·observed_state 누락 0건을 별도로 보존했다.

정답 문서 내부의 다른 업무 근거 사용 질의 0개, 정답 설명은 있지만 사용 근거가 없는 질의 40개다. 인용·업무·속성·같은 수행 범위를 확인한 실제 사용 근거만 상태·조건 대조에 썼다. 같은 부분 범위의 상반된 참조를 선택하지 않았고, 0근거·미검증·누락을 조건 판정 성공으로 세지 않았다.

이전 원본 9,098파일, 보호 코드 40파일, 새 입력 77파일, 원출력 789파일의 경로 집합·SHA-256·바이트 수를 검사 전후 대조했다. 직전 holdout의 41개 bundle 파일은 dev에 byte 동일하게 남아 있다. 개발 실행의 본문·기존 메타데이터 원응답도 직전 원응답과 대조했다.

코드 동결 → 구현자 첫 열람 → 입력 동결 → 단일 시도 선점 → 실행 → 원출력 동결 → 독립 감사 순서를 확인했다. 같은 소유자·후보·원질문·limit20·v1·메타데이터·쿼터·시계·여섯 순열과 검색 전후 DB 상태를 대조했다. SQLite는 읽기 전용으로 열었고 DB 바이트 해시도 읽기 전후 확인했다.

검토 전/후 질의·근거·업무·초점 변경을 실제 필드 차이로 기록하고 QA 변경 기록과 연결했다. PDF는 표준 라이브러리의 한정된 CMap 문자 해독으로 원문·저장 추출문·줄바꿈·토큰을 대조했다. saved-result-diagnostics.json의 출처 해시·검색 지표·상태/범위/조건 집계·질의 간 관찰 일관성도 독립 계산과 대조했다.

최초 입력 생성은 본문에 소유자 ID 표기가 있어 검색 전에 중단되었다. 원본·검토본·최초 실패 기록을 보존하고 허용된 사람용 텍스트 72개 구간의 표시명만 기계 치환한 입력 사본으로 생성을 다시 진행했다. 원래 gold QA는 원본 기준으로 따로 대조했고, 정규화는 raw/reviewed → normalized → bundle 전 단계의 필드·해시로 검증했다. 구조 ID·정답·상태·범위 수치·단위·부분 이름은 그대로다. 입력 준비 재실행은 새 검색 재실행과 구분하며, 실제 검색은 세 방식 각 한 번이다.

오프라인 주석에는 원래 업무 24개를 보존하면서 조회 소유자 문맥용 업무 ID 35개를 추가했다. 교차 소유자 근거 36개와 질문 초점 4개의 lookup ID만 provenance와 함께 연결했으며, 원래 업무 ID·이름·별칭·인용·상태·범위·질의·정답은 보존했다. 864개 질문/동일 소유자 후보 조합의 원 근거 ID 연결이 변하지 않았는지 독립 대조했다. 최종 연결은 raw/reviewed → 표시명 정규화 → 소유자 문맥 주석 → bundle 순서다.

한계:

- 감사 통과는 저장 자료·계산·한정된 참조의 일치이며 의미 정확성이나 검색 개선의 보증이 아니다.
- 질문 대상·인용 사실·수행 범위·조건 충족·검색 적중을 서로 대신하여 성공 처리하지 않는다.
- 누락 근거·missing·unavailable·참조 충돌은 성공으로 계산하지 않는다. used claim만 평가하며 주석 완전성·사건 시점·전체 자연어를 보증하지 않는다.
- 사전 미열람·역할 분리·각 방식 한 번 실행은 기록에 의한 확인이며 OS 격리나 기록되지 않은 외부 실행 부재의 증명은 아니다.
- family_id는 서비스 fixture에서 접근 가능한 값이며 검색 입력에 전달되지 않는 정답 주석과 구별한다.
- PDF 검사는 생성기의 한 글꼴 Identity-H/ToUnicode/TJ 형태에 한정한 문자 대조이며 렌더링이나 범용 PDF 해석의 보증은 아니다.

상세 근거와 모든 실패는 같은 이름의 JSON에 보존했다.
