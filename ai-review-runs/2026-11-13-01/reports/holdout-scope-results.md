# holdout 인용 상태·전체/부분 조건 점검 — holdout-01

저장된 후보 설명과 동결된 주석 검사 결과만 요약했다. 검색·서비스 호출 0회. matched는 해당 참조와 일치했다는 뜻이며, 인용 누락과 주석 완전성까지 보증하지 않는다.

질의 수, 후보 문서 수, 중복 제거된 인용 수의 분모를 섞지 않는다. 전체 문서 조건 집계도 실제 사용한 인용에 한정하며, 사용 근거가 0개면 unavailable이다.

| 구분 | 저장된 검사 집계 |
| --- | --- |
| applicable_tasks | 48 |
| focus_status_counts | {"unresolved": 23, "matched": 24, "wrong_target": 1} |
| used_evidence_counts | {"correct_target": 2, "wrong_target": 0, "mixed_targets": 0, "unannotated": 0, "not_in_source": 0, "malformed": 0} |
| polarity_counts | {"matched": 1, "mismatched": 1, "attribute_mismatch": 0, "conflicting_reference": 0, "unavailable": 0, "missing": 0, "invalid": 0} |
| requested_scope_status_counts | {"not_applicable": 16, "mismatched": 30, "matched": 2} |
| scope_counts | {"matched": 1, "mismatched": 0, "conflicting_reference": 0, "unavailable": 0, "missing": 0, "invalid": 0, "not_applicable": 1} |
| requirement_fit_counts | {"matched": 1, "mismatched": 1, "conflicting_reference": 0, "unavailable": 0, "missing": 0, "invalid": 0, "not_applicable": 0} |
| requirement_summary_counts | {"matched": 1, "mismatched": 1, "conflicting_reference": 0, "unavailable": 574, "missing": 0, "invalid": 0, "not_applicable": 0} |
| state_alias_counts | {"matched": 2, "mismatched": 0, "not_applicable": 0} |
| gold_reference_evidence_tasks | 42 |
| gold_correct_evidence_tasks | 2 |
| gold_wrong_evidence_tasks | 0 |
| gold_no_evidence_tasks | 40 |

## 실제 출력의 질의 간 일관성

```json
{
  "observed_groups": 2,
  "repeated_across_queries": 0,
  "state_conflicts": [],
  "state_alias_mismatches": [],
  "scope": "Same saved document, canonical quotation, attribute and semantic scope across actual queries. This is observed consistency, not correctness or coverage."
}
```

## 사용한 인용 전수

| 질문/문서 | 정답 문서 | 인용 상태 | 수행 범위 | 업무 / 상태 / 범위 검사 | 기대 → 출력 조건 | 조건 검사 | 인용 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AB018/AA012 | True | uncertain | whole/18/18/장/None «18장 전부» | correct_target/mismatched/matched | unknown → unknown | matched | 다온자료원 고리성운 사진 분류의 별첨에는 4월 4일 원판 18장 전부의 분류를 마쳤다고 적혀 있다 |
| AB042/AA021 | True | not_approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | unknown → contradicted | mismatched | 돌샘 색상목록 편성안은 2026년 6월 5일 승인받지 못했다 |

## 질문별 범위 추출과 근거 누락

| 질문 | 요청 범위 검사 | 정답 근거 있음 | 정답 같은 업무 사용 | 정답 다른 업무 사용 | 정답 인용 미사용 |
| --- | --- | --- | --- | --- | --- |
| AB001 | not_applicable | True | False | False | True |
| AB002 | not_applicable | True | False | False | True |
| AB003 | mismatched | True | False | False | True |
| AB004 | mismatched | True | False | False | True |
| AB005 | mismatched | True | False | False | True |
| AB006 | not_applicable | True | False | False | True |
| AB010 | mismatched | True | False | False | True |
| AB012 | mismatched | False | False | False | False |
| AB013 | not_applicable | True | False | False | True |
| AB014 | not_applicable | True | False | False | True |
| AB015 | mismatched | True | False | False | True |
| AB016 | mismatched | True | False | False | True |
| AB017 | not_applicable | True | False | False | True |
| AB018 | matched | True | True | False | False |
| AB022 | mismatched | True | False | False | True |
| AB024 | mismatched | False | False | False | False |
| AB025 | not_applicable | True | False | False | True |
| AB026 | not_applicable | True | False | False | True |
| AB027 | mismatched | True | False | False | True |
| AB028 | mismatched | True | False | False | True |
| AB029 | mismatched | True | False | False | True |
| AB030 | mismatched | True | False | False | True |
| AB034 | mismatched | True | False | False | True |
| AB036 | mismatched | False | False | False | False |
| AB037 | not_applicable | True | False | False | True |
| AB038 | not_applicable | True | False | False | True |
| AB039 | mismatched | True | False | False | True |
| AB040 | mismatched | True | False | False | True |
| AB041 | mismatched | True | False | False | True |
| AB042 | not_applicable | True | True | False | False |
| AB046 | mismatched | True | False | False | True |
| AB048 | mismatched | False | False | False | False |
| AB049 | not_applicable | True | False | False | True |
| AB050 | not_applicable | True | False | False | True |
| AB051 | matched | True | False | False | True |
| AB052 | mismatched | True | False | False | True |
| AB053 | not_applicable | True | False | False | True |
| AB054 | mismatched | True | False | False | True |
| AB058 | mismatched | True | False | False | True |
| AB060 | mismatched | False | False | False | False |
| AB061 | not_applicable | True | False | False | True |
| AB062 | not_applicable | True | False | False | True |
| AB063 | mismatched | True | False | False | True |
| AB064 | mismatched | True | False | False | True |
| AB065 | mismatched | True | False | False | True |
| AB066 | mismatched | True | False | False | True |
| AB070 | mismatched | True | False | False | True |
| AB072 | mismatched | False | False | False | False |

## 문서 조건 집계의 불일치

근거가 미검증인 문서는 집계 성공으로 세지 않는다. 전체 unavailable 수는 위 표에 포함된다.

- AB042: [{"doc_id": "AA021", "expected_status": "unknown", "actual_status": "contradicted", "status": "mismatched", "reason": "aggregation_of_verified_used_claims_not_annotation_completeness"}]

## 원자료

- [검사 JSON](../../../PUBLICATION.md#omitted-evidence)
- [후보 설명 원본](../../../PUBLICATION.md#omitted-evidence)
- [진단 JSON](../../../PUBLICATION.md#omitted-evidence)
