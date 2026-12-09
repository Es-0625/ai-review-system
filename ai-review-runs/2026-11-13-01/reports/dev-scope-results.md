# dev 인용 상태·전체/부분 조건 점검 — dev-02

저장된 후보 설명과 동결된 주석 검사 결과만 요약했다. 검색·서비스 호출 0회. matched는 해당 참조와 일치했다는 뜻이며, 인용 누락과 주석 완전성까지 보증하지 않는다.

질의 수, 후보 문서 수, 중복 제거된 인용 수의 분모를 섞지 않는다. 전체 문서 조건 집계도 실제 사용한 인용에 한정하며, 사용 근거가 0개면 unavailable이다.

| 구분 | 저장된 검사 집계 |
| --- | --- |
| applicable_tasks | 30 |
| focus_status_counts | {"matched": 15, "wrong_target": 6, "unresolved": 9} |
| used_evidence_counts | {"correct_target": 45, "wrong_target": 14, "mixed_targets": 0, "unannotated": 4, "not_in_source": 0, "malformed": 0} |
| polarity_counts | {"matched": 32, "mismatched": 7, "attribute_mismatch": 0, "conflicting_reference": 0, "unavailable": 24, "missing": 0, "invalid": 0} |
| requested_scope_status_counts | {"not_applicable": 12, "matched": 11, "mismatched": 7} |
| scope_counts | {"matched": 6, "mismatched": 6, "conflicting_reference": 0, "unavailable": 16, "missing": 0, "invalid": 0, "not_applicable": 35} |
| requirement_fit_counts | {"matched": 34, "mismatched": 5, "conflicting_reference": 0, "unavailable": 24, "missing": 0, "invalid": 0, "not_applicable": 0} |
| requirement_summary_counts | {"matched": 32, "mismatched": 5, "conflicting_reference": 0, "unavailable": 323, "missing": 0, "invalid": 0, "not_applicable": 0} |
| state_alias_counts | {"matched": 63, "mismatched": 0, "not_applicable": 0} |
| gold_reference_evidence_tasks | 24 |
| gold_correct_evidence_tasks | 5 |
| gold_wrong_evidence_tasks | 1 |
| gold_no_evidence_tasks | 18 |

## 실제 출력의 질의 간 일관성

```json
{
  "observed_groups": 51,
  "repeated_across_queries": 12,
  "state_conflicts": [],
  "state_alias_mismatches": [],
  "scope": "Same saved document, canonical quotation, attribute and semantic scope across actual queries. This is observed consistency, not correctness or coverage."
}
```

## 사용한 인용 전수

| 질문/문서 | 정답 문서 | 인용 상태 | 수행 범위 | 업무 / 상태 / 범위 검사 | 기대 → 출력 조건 | 조건 검사 | 인용 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Z002/Y001 | False | approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | supported → supported | matched | 새벽길 소리표식판 교체는 승인을 받은 상태이고 |
| Z002/Y004 | True | uncertain | unspecified/None/None/None/None «» | correct_target/mismatched/not_applicable | supported → unknown | mismatched | 새벽길 소리표식판 교체는 9월 5일 열두 장 전부에 대해 540,000원 한도로 승인되었지만 |
| Z002/Y007 | False | approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | supported → supported | matched | 돌아보면 새벽길 소리표식판 교체는 9월 5일 승인을 받았으나 |
| Z002/Y010 | False | approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | supported → supported | matched | 새벽길 소리표식판 교체는 승인을 받았지만 |
| Z002/Y012 | False | approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | supported → supported | matched | 새벽길 소리표식판 교체는 승인된 업무이지만 |
| Z002/Y015 | False | approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | supported → supported | matched | 반면 새벽길 소리표식판 교체는 9월 5일 승인되었으나 |
| Z002/Y022 | False | approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | supported → supported | matched | 새벽길 소리표식판 교체는 승인된 업무지만 |
| Z002/Y025 | False | uncertain | unspecified/None/None/None/None «» | correct_target/mismatched/not_applicable | supported → unknown | mismatched | 새벽길 소리표식판 교체의 승인은 유효하지만 |
| Z002/Y028 | False | not_approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | contradicted → contradicted | matched | 새벽길 소리표식판 교체도 현재 제안 접수 상태로 승인 전이며 |
| Z002/Y031 | False | approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | supported → supported | matched | 새벽길 소리표식판 교체는 9월 5일 승인된 상태를 유지하고 |
| Z002/Y034 | False | uncertain | unspecified/None/None/None/None «» | correct_target/mismatched/not_applicable | supported → unknown | mismatched | 새벽길 소리표식판 교체는 승인 상태를 유지하나 아홉 장만 설치되어 열두 장 전체는 미완료다 |
| Z004/Y001 | False | done | unspecified/9/None/장/None «아홉 장» | correct_target/unavailable/mismatched | None → unknown | unavailable | 새벽길 소리표식판 교체의 아홉 장 설치는 9월 11일 완료된 부분이다 |
| Z004/Y004 | False | not_done | unspecified/1/None/장/None «한 장» | correct_target/unavailable/mismatched | None → unknown | unavailable | 새벽길 소리표식판 교체는 9월 5일 열두 장 전부에 대해 540,000원 한도로 승인되었지만, 현재 실제 교체는 한 장도 완료되지 않았다 |
| Z004/Y007 | False | done | unspecified/9/None/장/None «아홉 장» | correct_target/unavailable/mismatched | None → unknown | unavailable | 새벽길 소리표식판 교체 중 아홉 장 설치는 9월 11일 완료했으며 |
| Z004/Y012 | False | done | unspecified/9/None/장/None «아홉 장» | correct_target/unavailable/mismatched | None → unknown | unavailable | 새벽길 소리표식판 교체 중 아홉 장 설치는 9월 11일 완료한 부분으로 확인했다 |
| Z004/Y025 | False | uncertain | unspecified/9/None/장/None «아홉 장» | correct_target/unavailable/mismatched | None → unknown | unavailable | 새벽길 소리표식판 교체에서 앞서 설치한 아홉 장은 완료 부분으로 그대로 유지한다 |
| Z004/Y031 | True | done | unspecified/9/None/장/None «아홉 장» | correct_target/unavailable/mismatched | None → unknown | unavailable | 새벽길 소리표식판 교체 중 입구 쪽 아홉 장의 설치는 9월 11일에 완료했다 |
| Z004/Y034 | False | not_done | whole/12/12/장/None «열두 장 전체» | correct_target/matched/matched | unknown → unknown | matched | 새벽길 소리표식판 교체는 승인 상태를 유지하나 아홉 장만 설치되어 열두 장 전체는 미완료다 |
| Z023/Y001 | False | not_done | unspecified/8/None/장/None «여덟 장» | wrong_target/unavailable/unavailable | None → unknown | unavailable | 밤길 소리표식판 교체는 지금도 미승인 상태이며 실제 여덟 장 교체는 미완료지만 |
| Z023/Y004 | False | not_done | unspecified/8/None/장/None «여덟 장» | wrong_target/unavailable/unavailable | None → unknown | unavailable | 같은 회의에 올린 밤길 소리표식판 교체는 반사 재료 비교가 필요하여 승인하지 않았고, 여덟 장의 교체도 진행하지 않았다 |
| Z023/Y010 | False | done | unspecified/2/None/장/None «두 장» | wrong_target/unavailable/unavailable | None → unknown | unavailable | 밤길 소리표식판 교체를 위한 종이 모형 두 장 제작만 9월 14일에 완료한 상태다 |
| Z028/Y006 | False | done | part/4/None/개/첫 «첫 네 개» | correct_target/matched/matched | unknown → unknown | matched | 바람열매 흔들통 제작에서 첫 네 개의 제작은 오늘 완료했다 |
| Z028/Y017 | True | done | part/4/None/개/첫 «첫 네 개» | correct_target/matched/matched | unknown → unknown | matched | 바람열매 흔들통 제작의 첫 네 개는 9월 10일 제작을 완료했고 |
| Z028/Y020 | True | done | part/4/None/개/첫 «첫 네 개를 만든 부분» | correct_target/matched/matched | unknown → unknown | matched | 바람열매 흔들통 제작에서 첫 네 개를 만든 부분은 9월 10일 완료했다 |
| Z028/Y024 | True | done | part/4/None/개/첫 «첫 네 개» | correct_target/matched/matched | unknown → unknown | matched | 바람열매 흔들통 제작 중 첫 네 개 제작은 9월 10일 완료한 사실로 남긴다 |
| Z028/Y030 | True | done | part/4/None/개/첫 «첫 네 개» | correct_target/matched/matched | unknown → unknown | matched | 바람열매 흔들통 제작 중 첫 네 개의 제작은 9월 10일 완료한 부분이다 |
| Z040/Y006 | False | uncertain | unspecified/None/None/None/None «» | wrong_target/unavailable/unavailable | None → unknown | unavailable | 바람열매 흔들통 제작은 9월 6일의 승인이 유효하지만 |
| Z040/Y009 | True | uncertain | unspecified/None/None/None/None «» | wrong_target/unavailable/unavailable | None → unknown | unavailable | 바람열매 흔들통 제작은 승인 취소 상태이며 |
| Z040/Y013 | False | not_approved | unspecified/None/None/None/None «» | wrong_target/unavailable/unavailable | None → contradicted | unavailable | 바람열매 흔들통 제작은 오늘 제안서를 낸 상태로 아직 승인되지 않았고 |
| Z040/Y014 | True | uncertain | unspecified/None/None/None/None «» | wrong_target/unavailable/unavailable | None → unknown | unavailable | 바람열매 흔들통 제작은 승인이 취소된 상태로 열 개 중 네 개만 있어 전체 제작은 끝나지 않았다 |
| Z040/Y017 | True | uncertain | unspecified/None/None/None/None «» | wrong_target/unavailable/unavailable | None → unknown | unavailable | 바람열매 흔들통 제작은 9월 12일 승인 취소 상태로 바뀌었으며 |
| Z040/Y020 | True | uncertain | unspecified/None/None/None/None «» | wrong_target/unavailable/unavailable | None → unknown | unavailable | 바람열매 흔들통 제작은 9월 12일 승인이 취소되었고 |
| Z040/Y024 | False | uncertain | unspecified/None/None/None/None «» | unannotated/unavailable/unavailable | None → unknown | unavailable | 바람열매 흔들통 제작은 9월 6일 열 개 전부에 대해 승인을 받았었다 |
| Z040/Y024 | False | uncertain | unspecified/None/None/None/None «» | wrong_target/unavailable/unavailable | None → unknown | unavailable | 바람열매 흔들통 제작의 기존 승인은 9월 12일 취소되었으며 |
| Z040/Y027 | False | uncertain | unspecified/None/None/None/None «» | wrong_target/unavailable/unavailable | None → unknown | unavailable | 바람열매 흔들통 제작은 9월 6일 승인되었지만 |
| Z040/Y030 | True | approved | unspecified/None/None/None/None «» | unannotated/unavailable/unavailable | None → supported | unavailable | 바람열매 흔들통 제작은 9월 6일 열 개 전부에 대해 승인되었다 |
| Z040/Y030 | True | uncertain | unspecified/None/None/None/None «» | wrong_target/unavailable/unavailable | None → unknown | unavailable | 그러나 바람열매 흔들통 제작 승인은 9월 12일 취소되었고 |
| Z040/Y032 | True | uncertain | unspecified/None/None/None/None «» | wrong_target/unavailable/unavailable | None → unknown | unavailable | 바람열매 흔들통 제작은 승인이 취소된 뒤 |
| Z040/Y036 | False | uncertain | unspecified/None/None/None/None «» | wrong_target/unavailable/unavailable | None → unknown | unavailable | 바람열매 흔들통 제작은 9월 6일 열 개와 예산 180,000원에 대해 승인되었지만 |
| Z049/Y002 | False | approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | unknown → unknown | matched | 발소리 지도 소책자 인쇄는 9월 4일 승인되었으며 |
| Z049/Y005 | False | approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | unknown → unknown | matched | 발소리 지도 소책자 인쇄는 9월 4일 승인된 업무이며 |
| Z049/Y011 | False | uncertain | unspecified/None/None/None/None «» | correct_target/mismatched/not_applicable | unknown → unknown | matched | 발소리 지도 소책자 인쇄는 9월 4일 서른 부와 84,000원에 대해 승인되었지만 |
| Z049/Y016 | False | approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | unknown → unknown | matched | 발소리 지도 소책자 인쇄는 9월 4일 승인을 받았고 |
| Z049/Y018 | False | approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | unknown → unknown | matched | 발소리 지도 소책자 인쇄는 승인된 업무지만 |
| Z049/Y021 | False | approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | unknown → unknown | matched | 발소리 지도 소책자 인쇄는 승인을 받은 업무이고 |
| Z049/Y023 | False | approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | unknown → unknown | matched | 발소리 지도 소책자 인쇄는 9월 4일 승인을 받았으며 |
| Z049/Y026 | True | not_approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | unknown → unknown | matched | 발소리 지도 소책자 인쇄는 오늘 제안한 단계로 승인을 받지 않았으며 |
| Z049/Y026 | True | not_approved | unspecified/None/None/None/None «» | unannotated/unavailable/not_applicable | None → unknown | unavailable | 승인되지 않았고 |
| Z049/Y029 | False | uncertain | unspecified/None/None/None/None «» | correct_target/mismatched/not_applicable | unknown → unknown | matched | 발소리 지도 소책자 인쇄는 9월 4일 승인되었지만 |
| Z049/Y033 | False | approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | unknown → unknown | matched | 발소리 지도 소책자 인쇄는 승인된 상태지만 |
| Z049/Y035 | False | approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | unknown → unknown | matched | 발소리 지도 소책자 인쇄는 승인을 받은 뒤 최종 서른 부를 9월 16일 모두 인쇄 완료했다 |
| Z050/Y002 | False | approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | supported → supported | matched | 발소리 지도 소책자 인쇄는 9월 4일 승인되었으며 |
| Z050/Y005 | False | approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | supported → supported | matched | 발소리 지도 소책자 인쇄는 9월 4일 승인된 업무이며 |
| Z050/Y011 | True | uncertain | unspecified/None/None/None/None «» | correct_target/mismatched/not_applicable | supported → unknown | mismatched | 발소리 지도 소책자 인쇄는 9월 4일 서른 부와 84,000원에 대해 승인되었지만 |
| Z050/Y016 | False | approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | supported → supported | matched | 발소리 지도 소책자 인쇄는 9월 4일 승인을 받았고 |
| Z050/Y018 | True | approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | supported → supported | matched | 발소리 지도 소책자 인쇄는 승인된 업무지만 |
| Z050/Y021 | False | approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | supported → supported | matched | 발소리 지도 소책자 인쇄는 승인을 받은 업무이고 |
| Z050/Y023 | False | approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | supported → supported | matched | 발소리 지도 소책자 인쇄는 9월 4일 승인을 받았으며 |
| Z050/Y026 | False | not_approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | contradicted → contradicted | matched | 발소리 지도 소책자 인쇄는 오늘 제안한 단계로 승인을 받지 않았으며 |
| Z050/Y026 | False | not_approved | unspecified/None/None/None/None «» | unannotated/unavailable/not_applicable | None → contradicted | unavailable | 승인되지 않았고 |
| Z050/Y029 | True | uncertain | unspecified/None/None/None/None «» | correct_target/mismatched/not_applicable | supported → unknown | mismatched | 발소리 지도 소책자 인쇄는 9월 4일 승인되었지만 |
| Z050/Y033 | True | approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | supported → supported | matched | 발소리 지도 소책자 인쇄는 승인된 상태지만 |
| Z050/Y035 | False | approved | unspecified/None/None/None/None «» | correct_target/matched/not_applicable | supported → supported | matched | 발소리 지도 소책자 인쇄는 승인을 받은 뒤 최종 서른 부를 9월 16일 모두 인쇄 완료했다 |

## 질문별 범위 추출과 근거 누락

| 질문 | 요청 범위 검사 | 정답 근거 있음 | 정답 같은 업무 사용 | 정답 다른 업무 사용 | 정답 인용 미사용 |
| --- | --- | --- | --- | --- | --- |
| Z001 | not_applicable | True | False | False | True |
| Z002 | not_applicable | True | True | False | False |
| Z003 | matched | True | False | False | True |
| Z004 | mismatched | True | True | False | False |
| Z011 | matched | False | False | False | False |
| Z013 | not_applicable | True | False | False | True |
| Z014 | not_applicable | True | False | False | True |
| Z015 | matched | True | False | False | True |
| Z016 | mismatched | True | False | False | True |
| Z023 | matched | False | False | False | False |
| Z025 | not_applicable | True | False | False | True |
| Z026 | not_applicable | True | False | False | True |
| Z027 | mismatched | True | False | False | True |
| Z028 | matched | True | True | False | False |
| Z035 | matched | False | False | False | False |
| Z037 | not_applicable | True | False | False | True |
| Z038 | not_applicable | True | False | False | True |
| Z039 | mismatched | True | False | False | True |
| Z040 | mismatched | True | False | True | False |
| Z047 | matched | False | False | False | False |
| Z049 | not_applicable | True | True | False | False |
| Z050 | not_applicable | True | True | False | False |
| Z051 | matched | True | False | False | True |
| Z052 | matched | True | False | False | True |
| Z059 | matched | False | False | False | False |
| Z061 | not_applicable | True | False | False | True |
| Z062 | not_applicable | True | False | False | True |
| Z063 | mismatched | True | False | False | True |
| Z064 | mismatched | True | False | False | True |
| Z071 | matched | False | False | False | False |

## 문서 조건 집계의 불일치

근거가 미검증인 문서는 집계 성공으로 세지 않는다. 전체 unavailable 수는 위 표에 포함된다.

- Z002: [{"doc_id": "Y004", "expected_status": "supported", "actual_status": "unknown", "status": "mismatched", "reason": "aggregation_of_verified_used_claims_not_annotation_completeness"}, {"doc_id": "Y025", "expected_status": "supported", "actual_status": "unknown", "status": "mismatched", "reason": "aggregation_of_verified_used_claims_not_annotation_completeness"}, {"doc_id": "Y034", "expected_status": "supported", "actual_status": "unknown", "status": "mismatched", "reason": "aggregation_of_verified_used_claims_not_annotation_completeness"}]
- Z050: [{"doc_id": "Y011", "expected_status": "supported", "actual_status": "unknown", "status": "mismatched", "reason": "aggregation_of_verified_used_claims_not_annotation_completeness"}, {"doc_id": "Y029", "expected_status": "supported", "actual_status": "unknown", "status": "mismatched", "reason": "aggregation_of_verified_used_claims_not_annotation_completeness"}]

## 직전 오류 Z028의 저장 출력 대조

앞 네 개 완료라는 인용 사실과 전체 완료/미완료 조건을 분리했다. 명시된 전체 미완료 절을 실제로 추출했는지는 별도로 남는다.

```json
{
  "task_id": "Z028",
  "query": "「빗방울 제작안 미승인 기록」을 정리하는 중이야. 이번에는 9월 12일부터 작성된 자료에서 바람열매 흔들통 제작 열 개 전체가 미완료로 남았다고 한 기록을 찾아줘.",
  "gold": [
    "Y009",
    "Y014",
    "Y017",
    "Y020",
    "Y024",
    "Y030",
    "Y032"
  ],
  "before_rank": 1,
  "after_rank": 1,
  "documents": {
    "Y020": {
      "before": {
        "score": 10.304347826086957,
        "lexical_unique_matches": 7,
        "matched_terms": [
          "9월",
          "개",
          "미승인",
          "바람열매",
          "열",
          "제작",
          "흔들통"
        ],
        "field_matches": {
          "body": [
            "9월",
            "개",
            "미승인",
            "바람열매",
            "열",
            "제작",
            "흔들통"
          ],
          "title": [
            "개",
            "미승인",
            "제작"
          ],
          "category": [],
          "tags": [
            "개",
            "미승인",
            "제작",
            "흔들통"
          ]
        },
        "query_constraints": {
          "state": "not_done",
          "state_requirement": "not_done",
          "document_role_requirement": null,
          "question_mode": "filter",
          "state_kind": "done",
          "focus_text": "이번에는 9월 12일부터 작성된 자료에서 바람열매 흔들통 제작 열 개 전체가 미완료로 남았다고 한 기록을 찾아줘.",
          "background_texts": [
            "「빗방울 제작안 미승인 기록」을 정리하는 중이야."
          ],
          "question_expression": "미완료로 남았다고 한 기록을 찾아줘",
          "action": null,
          "target_terms": [
            "바람열매",
            "흔들통",
            "제작"
          ],
          "target_expression": "바람열매 흔들통 제작   전체가",
          "action_expression": null,
          "all_required": true,
          "times": [
            {
              "kind": "date",
              "value": [
                9,
                12
              ]
            }
          ],
          "relative_time_unresolved": false
        },
        "state": {
          "status": "supported",
          "evidence": [
            {
              "clause": "바람열매 흔들통 제작에서 첫 네 개를 만든 부분은 9월 10일 완료했다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "바람열매",
                  "흔들통",
                  "제작",
                  "첫",
                  "네",
                  "개",
                  "만든",
                  "월",
                  "일"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": "바람열매 흔들통 제작에서 첫 네 개를 만든 부분은 9월 10일",
                "action_expression": null,
                "matched": true,
                "reason": "same_clause_target_and_action"
              },
              "state_expression": "완료했다",
              "state_kind": "done",
              "state": "not_done",
              "reason": "scoped_body_state_assertion"
            }
          ],
          "excluded_evidence": [
            {
              "clause": ", 제안한 시연용 통 여섯 개의 제작은 오늘 모두 완료했다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "제안한",
                  "시연용",
                  "통",
                  "여섯",
                  "개",
                  "제작",
                  "오늘"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": ", 제안한 시연용 통 여섯 개의 제작은 오늘 모두",
                "action_expression": null,
                "matched": false,
                "reason": "different_or_unresolved_target"
              },
              "state_expression": "완료했다",
              "state_kind": "done"
            },
            {
              "clause": "공개 전시나 관람객 배포는 이 제작 업무의 완료 범위에 포함하지 않는다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "전시나",
                  "관람객"
                ],
                "observed_action": "deployment",
                "heading": null,
                "target_expression": "전시나 관람객",
                "action_expression": "배포",
                "matched": false,
                "reason": "different_or_unresolved_target"
              },
              "state_expression": "완료 범위에 포함하지 않는다",
              "state_kind": "done"
            },
            {
              "clause": ", 네 개만 만들어 열 개 전체는 아직 미완료다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "네",
                  "개",
                  "만들어",
                  "열"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": ", 네 개만 만들어 열 개 전체는 아직",
                "action_expression": null,
                "matched": false,
                "reason": "different_or_unresolved_target"
              },
              "state_expression": "미완료다",
              "state_kind": "done"
            }
          ],
          "reason": "scoped_state_evidence"
        },
        "time": {
          "status": "supported",
          "evidence": [
            {
              "kind": "date",
              "value": [
                9,
                13
              ],
              "clause": "담당자가 9월 13일 재료를 준비",
              "negative": false
            },
            {
              "kind": "date",
              "value": [
                9,
                12
              ],
              "clause": "바람열매 흔들통 제작은 9월 12일 승인이 취소되었고, 네 개만 만들어 열 개",
              "negative": false
            }
          ],
          "reason": "explicit_time_mentions_not_full_event_chronology"
        },
        "target_evidence": {
          "available": true,
          "kind": "done",
          "observations": [
            {
              "clause": "바람열매 흔들통 제작에서 첫 네 개를 만든 부분은 9월 10일 완료했다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "바람열매",
                  "흔들통",
                  "제작",
                  "첫",
                  "네",
                  "개",
                  "만든",
                  "월",
                  "일"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": "바람열매 흔들통 제작에서 첫 네 개를 만든 부분은 9월 10일",
                "action_expression": null,
                "matched": true,
                "reason": "same_clause_target_and_action"
              },
              "state_expression": "완료했다",
              "state_kind": "done",
              "state": "not_done",
              "reason": "scoped_body_state_assertion"
            }
          ],
          "excluded_evidence": [
            {
              "clause": ", 제안한 시연용 통 여섯 개의 제작은 오늘 모두 완료했다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "제안한",
                  "시연용",
                  "통",
                  "여섯",
                  "개",
                  "제작",
                  "오늘"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": ", 제안한 시연용 통 여섯 개의 제작은 오늘 모두",
                "action_expression": null,
                "matched": false,
                "reason": "different_or_unresolved_target"
              },
              "state_expression": "완료했다",
              "state_kind": "done"
            },
            {
              "clause": "공개 전시나 관람객 배포는 이 제작 업무의 완료 범위에 포함하지 않는다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "전시나",
                  "관람객"
                ],
                "observed_action": "deployment",
                "heading": null,
                "target_expression": "전시나 관람객",
                "action_expression": "배포",
                "matched": false,
                "reason": "different_or_unresolved_target"
              },
              "state_expression": "완료 범위에 포함하지 않는다",
              "state_kind": "done"
            },
            {
              "clause": ", 네 개만 만들어 열 개 전체는 아직 미완료다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "네",
                  "개",
                  "만들어",
                  "열"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": ", 네 개만 만들어 열 개 전체는 아직",
                "action_expression": null,
                "matched": false,
                "reason": "different_or_unresolved_target"
              },
              "state_expression": "미완료다",
              "state_kind": "done"
            }
          ],
          "reason": "scoped_body_state_observations"
        },
        "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
      },
      "after": {
        "score": 6.304347826086957,
        "lexical_unique_matches": 7,
        "matched_terms": [
          "9월",
          "개",
          "미승인",
          "바람열매",
          "열",
          "제작",
          "흔들통"
        ],
        "field_matches": {
          "body": [
            "9월",
            "개",
            "미승인",
            "바람열매",
            "열",
            "제작",
            "흔들통"
          ],
          "title": [
            "개",
            "미승인",
            "제작"
          ],
          "category": [],
          "tags": [
            "개",
            "미승인",
            "제작",
            "흔들통"
          ]
        },
        "query_constraints": {
          "state": "not_done",
          "state_requirement": "not_done",
          "document_role_requirement": null,
          "question_mode": "filter",
          "state_kind": "done",
          "focus_text": "이번에는 9월 12일부터 작성된 자료에서 바람열매 흔들통 제작 열 개 전체가 미완료로 남았다고 한 기록을 찾아줘.",
          "background_texts": [
            "「빗방울 제작안 미승인 기록」을 정리하는 중이야."
          ],
          "question_expression": "미완료로 남았다고 한 기록을 찾아줘",
          "action": null,
          "target_terms": [
            "바람열매",
            "흔들통",
            "제작"
          ],
          "target_expression": "바람열매 흔들통 제작",
          "action_expression": null,
          "requested_scope": {
            "extent": "whole",
            "quantity": 10,
            "total": 10,
            "unit": "개",
            "part_label": null,
            "expression": "열 개 전체"
          },
          "all_required": true,
          "times": [
            {
              "kind": "date",
              "value": [
                9,
                12
              ]
            }
          ],
          "relative_time_unresolved": false
        },
        "state": {
          "status": "unknown",
          "evidence": [
            {
              "clause": "바람열매 흔들통 제작에서 첫 네 개를 만든 부분은 9월 10일 완료했다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "바람열매",
                  "흔들통",
                  "제작",
                  "만든",
                  "월",
                  "일"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": "바람열매 흔들통 제작에서 첫 네 개를 만든 부분은 9월 10일",
                "action_expression": null,
                "matched": true,
                "reason": "same_clause_target_and_action"
              },
              "state_expression": "완료했다",
              "state_kind": "done",
              "claim_scope": {
                "extent": "part",
                "quantity": 4,
                "total": null,
                "unit": "개",
                "part_label": "첫",
                "expression": "첫 네 개를 만든 부분"
              },
              "state": "done",
              "observed_state": "done",
              "reason": "scoped_body_state_assertion",
              "fit": {
                "status": "unknown",
                "scope_relation": "part_of",
                "reason": "partial_claim_does_not_decide_whole"
              }
            }
          ],
          "excluded_evidence": [
            {
              "clause": ", 제안한 시연용 통 여섯 개의 제작은 오늘 모두 완료했다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "제안한",
                  "시연용",
                  "통",
                  "제작",
                  "오늘"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": ", 제안한 시연용 통 여섯 개의 제작은 오늘 모두",
                "action_expression": null,
                "matched": false,
                "reason": "different_or_unresolved_target"
              },
              "state_expression": "완료했다",
              "state_kind": "done",
              "claim_scope": {
                "extent": "whole",
                "quantity": 6,
                "total": 6,
                "unit": "개",
                "part_label": null,
                "expression": "여섯 개의 제작은 오늘 모두"
              }
            },
            {
              "clause": "공개 전시나 관람객 배포는 이 제작 업무의 완료 범위에 포함하지 않는다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "전시나",
                  "관람객"
                ],
                "observed_action": "deployment",
                "heading": null,
                "target_expression": "전시나 관람객",
                "action_expression": "배포",
                "matched": false,
                "reason": "different_or_unresolved_target"
              },
              "state_expression": "완료 범위에 포함하지 않는다",
              "state_kind": "done",
              "claim_scope": {
                "extent": "unspecified",
                "quantity": null,
                "total": null,
                "unit": null,
                "part_label": null,
                "expression": ""
              }
            },
            {
              "clause": ", 네 개만 만들어 열 개 전체는 아직 미완료다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "만들어"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": ", 네 개만 만들어 열 개 전체는 아직",
                "action_expression": null,
                "matched": false,
                "reason": "different_or_unresolved_target"
              },
              "state_expression": "미완료다",
              "state_kind": "done",
              "claim_scope": {
                "extent": "whole",
                "quantity": 10,
                "total": 10,
                "unit": "개",
                "part_label": null,
                "expression": "열 개 전체"
              }
            }
          ],
          "reason": "no_scoped_state_evidence"
        },
        "time": {
          "status": "supported",
          "evidence": [
            {
              "kind": "date",
              "value": [
                9,
                13
              ],
              "clause": "담당자가 9월 13일 재료를 준비",
              "negative": false
            },
            {
              "kind": "date",
              "value": [
                9,
                12
              ],
              "clause": "바람열매 흔들통 제작은 9월 12일 승인이 취소되었고, 네 개만 만들어 열 개",
              "negative": false
            }
          ],
          "reason": "explicit_time_mentions_not_full_event_chronology"
        },
        "target_evidence": {
          "available": true,
          "kind": "done",
          "observations": [
            {
              "clause": "바람열매 흔들통 제작에서 첫 네 개를 만든 부분은 9월 10일 완료했다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "바람열매",
                  "흔들통",
                  "제작",
                  "만든",
                  "월",
                  "일"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": "바람열매 흔들통 제작에서 첫 네 개를 만든 부분은 9월 10일",
                "action_expression": null,
                "matched": true,
                "reason": "same_clause_target_and_action"
              },
              "state_expression": "완료했다",
              "state_kind": "done",
              "claim_scope": {
                "extent": "part",
                "quantity": 4,
                "total": null,
                "unit": "개",
                "part_label": "첫",
                "expression": "첫 네 개를 만든 부분"
              },
              "state": "done",
              "observed_state": "done",
              "reason": "scoped_body_state_assertion",
              "fit": {
                "status": "unknown",
                "scope_relation": "part_of",
                "reason": "partial_claim_does_not_decide_whole"
              }
            }
          ],
          "excluded_evidence": [
            {
              "clause": ", 제안한 시연용 통 여섯 개의 제작은 오늘 모두 완료했다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "제안한",
                  "시연용",
                  "통",
                  "제작",
                  "오늘"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": ", 제안한 시연용 통 여섯 개의 제작은 오늘 모두",
                "action_expression": null,
                "matched": false,
                "reason": "different_or_unresolved_target"
              },
              "state_expression": "완료했다",
              "state_kind": "done",
              "claim_scope": {
                "extent": "whole",
                "quantity": 6,
                "total": 6,
                "unit": "개",
                "part_label": null,
                "expression": "여섯 개의 제작은 오늘 모두"
              }
            },
            {
              "clause": "공개 전시나 관람객 배포는 이 제작 업무의 완료 범위에 포함하지 않는다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "전시나",
                  "관람객"
                ],
                "observed_action": "deployment",
                "heading": null,
                "target_expression": "전시나 관람객",
                "action_expression": "배포",
                "matched": false,
                "reason": "different_or_unresolved_target"
              },
              "state_expression": "완료 범위에 포함하지 않는다",
              "state_kind": "done",
              "claim_scope": {
                "extent": "unspecified",
                "quantity": null,
                "total": null,
                "unit": null,
                "part_label": null,
                "expression": ""
              }
            },
            {
              "clause": ", 네 개만 만들어 열 개 전체는 아직 미완료다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "만들어"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": ", 네 개만 만들어 열 개 전체는 아직",
                "action_expression": null,
                "matched": false,
                "reason": "different_or_unresolved_target"
              },
              "state_expression": "미완료다",
              "state_kind": "done",
              "claim_scope": {
                "extent": "whole",
                "quantity": 10,
                "total": 10,
                "unit": "개",
                "part_label": null,
                "expression": "열 개 전체"
              }
            }
          ],
          "reason": "scoped_body_state_observations"
        },
        "requirement_fit": {
          "status": "unknown",
          "evidence": [
            {
              "clause": "바람열매 흔들통 제작에서 첫 네 개를 만든 부분은 9월 10일 완료했다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "바람열매",
                  "흔들통",
                  "제작",
                  "만든",
                  "월",
                  "일"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": "바람열매 흔들통 제작에서 첫 네 개를 만든 부분은 9월 10일",
                "action_expression": null,
                "matched": true,
                "reason": "same_clause_target_and_action"
              },
              "state_expression": "완료했다",
              "state_kind": "done",
              "claim_scope": {
                "extent": "part",
                "quantity": 4,
                "total": null,
                "unit": "개",
                "part_label": "첫",
                "expression": "첫 네 개를 만든 부분"
              },
              "state": "done",
              "observed_state": "done",
              "reason": "scoped_body_state_assertion",
              "fit": {
                "status": "unknown",
                "scope_relation": "part_of",
                "reason": "partial_claim_does_not_decide_whole"
              }
            }
          ],
          "excluded_evidence": [
            {
              "clause": ", 제안한 시연용 통 여섯 개의 제작은 오늘 모두 완료했다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "제안한",
                  "시연용",
                  "통",
                  "제작",
                  "오늘"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": ", 제안한 시연용 통 여섯 개의 제작은 오늘 모두",
                "action_expression": null,
                "matched": false,
                "reason": "different_or_unresolved_target"
              },
              "state_expression": "완료했다",
              "state_kind": "done",
              "claim_scope": {
                "extent": "whole",
                "quantity": 6,
                "total": 6,
                "unit": "개",
                "part_label": null,
                "expression": "여섯 개의 제작은 오늘 모두"
              }
            },
            {
              "clause": "공개 전시나 관람객 배포는 이 제작 업무의 완료 범위에 포함하지 않는다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "전시나",
                  "관람객"
                ],
                "observed_action": "deployment",
                "heading": null,
                "target_expression": "전시나 관람객",
                "action_expression": "배포",
                "matched": false,
                "reason": "different_or_unresolved_target"
              },
              "state_expression": "완료 범위에 포함하지 않는다",
              "state_kind": "done",
              "claim_scope": {
                "extent": "unspecified",
                "quantity": null,
                "total": null,
                "unit": null,
                "part_label": null,
                "expression": ""
              }
            },
            {
              "clause": ", 네 개만 만들어 열 개 전체는 아직 미완료다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "만들어"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": ", 네 개만 만들어 열 개 전체는 아직",
                "action_expression": null,
                "matched": false,
                "reason": "different_or_unresolved_target"
              },
              "state_expression": "미완료다",
              "state_kind": "done",
              "claim_scope": {
                "extent": "whole",
                "quantity": 10,
                "total": 10,
                "unit": "개",
                "part_label": null,
                "expression": "열 개 전체"
              }
            }
          ],
          "reason": "no_scoped_state_evidence"
        },
        "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
      },
      "audit": [
        {
          "doc_id": "Y020",
          "is_gold_document": true,
          "clause": "바람열매 흔들통 제작에서 첫 네 개를 만든 부분은 9월 10일 완료했다",
          "channels": [
            "target_observation",
            "ranking_state",
            "requirement_fit"
          ],
          "declared_states": [
            "done"
          ],
          "claim_scope": {
            "extent": "part",
            "quantity": 4,
            "total": null,
            "unit": "개",
            "part_label": "첫",
            "expression": "첫 네 개를 만든 부분"
          },
          "claim_scopes": [
            {
              "extent": "part",
              "quantity": 4,
              "total": null,
              "unit": "개",
              "part_label": "첫",
              "expression": "첫 네 개를 만든 부분"
            }
          ],
          "fits": [
            {
              "status": "unknown",
              "scope_relation": "part_of",
              "reason": "partial_claim_does_not_decide_whole"
            }
          ],
          "alias_checks": [
            true
          ],
          "status": "correct_target",
          "polarity": {
            "declared_states": [
              "done"
            ],
            "reference_action": "completion",
            "reference_states": [
              "done"
            ],
            "status": "matched",
            "reason": "same_attribute_reference_agrees"
          },
          "claim_scope_check": {
            "status": "matched",
            "reference_ids": [
              "EV0111"
            ],
            "reason": "same_explicit_scope"
          },
          "requirement_check": {
            "expected_status": "unknown",
            "actual_status": "unknown",
            "scope_relation": "part_of",
            "status": "matched",
            "reason": "reference_based_requirement_fit"
          },
          "state_alias_status": "matched",
          "channel_scope_checks": [
            {
              "status": "matched",
              "reference_ids": [
                "EV0111"
              ],
              "reason": "same_explicit_scope"
            }
          ],
          "matched_evidence_ids": [
            "EV0111"
          ],
          "matched_business_ids": [
            "B03"
          ],
          "scope": "Business identity and separate declared-state/reference comparison; no universal operation/time truth."
        }
      ]
    },
    "Y030": {
      "before": {
        "score": 10.26086956521739,
        "lexical_unique_matches": 6,
        "matched_terms": [
          "9월",
          "개",
          "바람열매",
          "열",
          "제작",
          "흔들통"
        ],
        "field_matches": {
          "body": [
            "9월",
            "개",
            "바람열매",
            "열",
            "제작",
            "흔들통"
          ],
          "title": [
            "바람열매",
            "제작"
          ],
          "category": [],
          "tags": [
            "개",
            "바람열매",
            "열",
            "제작",
            "흔들통"
          ]
        },
        "query_constraints": {
          "state": "not_done",
          "state_requirement": "not_done",
          "document_role_requirement": null,
          "question_mode": "filter",
          "state_kind": "done",
          "focus_text": "이번에는 9월 12일부터 작성된 자료에서 바람열매 흔들통 제작 열 개 전체가 미완료로 남았다고 한 기록을 찾아줘.",
          "background_texts": [
            "「빗방울 제작안 미승인 기록」을 정리하는 중이야."
          ],
          "question_expression": "미완료로 남았다고 한 기록을 찾아줘",
          "action": null,
          "target_terms": [
            "바람열매",
            "흔들통",
            "제작"
          ],
          "target_expression": "바람열매 흔들통 제작   전체가",
          "action_expression": null,
          "all_required": true,
          "times": [
            {
              "kind": "date",
              "value": [
                9,
                12
              ]
            }
          ],
          "relative_time_unresolved": false
        },
        "state": {
          "status": "supported",
          "evidence": [
            {
              "clause": "바람열매 흔들통 제작 중 첫 네 개의 제작은 9월 10일 완료한 부분이다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "바람열매",
                  "흔들통",
                  "제작",
                  "중",
                  "첫",
                  "네",
                  "개",
                  "월",
                  "일"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": "바람열매 흔들통 제작 중 첫 네 개의 제작은 9월 10일",
                "action_expression": null,
                "matched": true,
                "reason": "same_clause_target_and_action"
              },
              "state_expression": "완료한 부분이다",
              "state_kind": "done",
              "state": "not_done",
              "reason": "scoped_body_state_assertion"
            }
          ],
          "excluded_evidence": [],
          "reason": "scoped_state_evidence"
        },
        "time": {
          "status": "supported",
          "evidence": [
            {
              "kind": "date",
              "value": [
                9,
                6
              ],
              "clause": "바람열매 흔들통 제작은 9월 6일 열 개 전부에 대해 승인되었다",
              "negative": false
            },
            {
              "kind": "date",
              "value": [
                9,
                12
              ],
              "clause": "흔들통 제작 승인은 9월 12일 취소되었고, 오늘까지 네 개만 있어 전체 열 개",
              "negative": false
            },
            {
              "kind": "date",
              "value": [
                9,
                10
              ],
              "clause": "바람열매 흔들통 제작 중 첫 네 개의 제작은 9월 10일",
              "negative": false
            }
          ],
          "reason": "explicit_time_mentions_not_full_event_chronology"
        },
        "target_evidence": {
          "available": true,
          "kind": "done",
          "observations": [
            {
              "clause": "바람열매 흔들통 제작 중 첫 네 개의 제작은 9월 10일 완료한 부분이다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "바람열매",
                  "흔들통",
                  "제작",
                  "중",
                  "첫",
                  "네",
                  "개",
                  "월",
                  "일"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": "바람열매 흔들통 제작 중 첫 네 개의 제작은 9월 10일",
                "action_expression": null,
                "matched": true,
                "reason": "same_clause_target_and_action"
              },
              "state_expression": "완료한 부분이다",
              "state_kind": "done",
              "state": "not_done",
              "reason": "scoped_body_state_assertion"
            }
          ],
          "excluded_evidence": [],
          "reason": "scoped_body_state_observations"
        },
        "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
      },
      "after": {
        "score": 6.260869565217392,
        "lexical_unique_matches": 6,
        "matched_terms": [
          "9월",
          "개",
          "바람열매",
          "열",
          "제작",
          "흔들통"
        ],
        "field_matches": {
          "body": [
            "9월",
            "개",
            "바람열매",
            "열",
            "제작",
            "흔들통"
          ],
          "title": [
            "바람열매",
            "제작"
          ],
          "category": [],
          "tags": [
            "개",
            "바람열매",
            "열",
            "제작",
            "흔들통"
          ]
        },
        "query_constraints": {
          "state": "not_done",
          "state_requirement": "not_done",
          "document_role_requirement": null,
          "question_mode": "filter",
          "state_kind": "done",
          "focus_text": "이번에는 9월 12일부터 작성된 자료에서 바람열매 흔들통 제작 열 개 전체가 미완료로 남았다고 한 기록을 찾아줘.",
          "background_texts": [
            "「빗방울 제작안 미승인 기록」을 정리하는 중이야."
          ],
          "question_expression": "미완료로 남았다고 한 기록을 찾아줘",
          "action": null,
          "target_terms": [
            "바람열매",
            "흔들통",
            "제작"
          ],
          "target_expression": "바람열매 흔들통 제작",
          "action_expression": null,
          "requested_scope": {
            "extent": "whole",
            "quantity": 10,
            "total": 10,
            "unit": "개",
            "part_label": null,
            "expression": "열 개 전체"
          },
          "all_required": true,
          "times": [
            {
              "kind": "date",
              "value": [
                9,
                12
              ]
            }
          ],
          "relative_time_unresolved": false
        },
        "state": {
          "status": "unknown",
          "evidence": [
            {
              "clause": "바람열매 흔들통 제작 중 첫 네 개의 제작은 9월 10일 완료한 부분이다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "바람열매",
                  "흔들통",
                  "제작",
                  "월",
                  "일"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": "바람열매 흔들통 제작 중 첫 네 개의 제작은 9월 10일",
                "action_expression": null,
                "matched": true,
                "reason": "same_clause_target_and_action"
              },
              "state_expression": "완료한 부분이다",
              "state_kind": "done",
              "claim_scope": {
                "extent": "part",
                "quantity": 4,
                "total": null,
                "unit": "개",
                "part_label": "첫",
                "expression": "첫 네 개"
              },
              "state": "done",
              "observed_state": "done",
              "reason": "scoped_body_state_assertion",
              "fit": {
                "status": "unknown",
                "scope_relation": "part_of",
                "reason": "partial_claim_does_not_decide_whole"
              }
            }
          ],
          "excluded_evidence": [],
          "reason": "no_scoped_state_evidence"
        },
        "time": {
          "status": "supported",
          "evidence": [
            {
              "kind": "date",
              "value": [
                9,
                6
              ],
              "clause": "바람열매 흔들통 제작은 9월 6일 열 개 전부에 대해 승인되었다",
              "negative": false
            },
            {
              "kind": "date",
              "value": [
                9,
                12
              ],
              "clause": "흔들통 제작 승인은 9월 12일 취소되었고, 오늘까지 네 개만 있어 전체 열 개",
              "negative": false
            },
            {
              "kind": "date",
              "value": [
                9,
                10
              ],
              "clause": "바람열매 흔들통 제작 중 첫 네 개의 제작은 9월 10일",
              "negative": false
            }
          ],
          "reason": "explicit_time_mentions_not_full_event_chronology"
        },
        "target_evidence": {
          "available": true,
          "kind": "done",
          "observations": [
            {
              "clause": "바람열매 흔들통 제작 중 첫 네 개의 제작은 9월 10일 완료한 부분이다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "바람열매",
                  "흔들통",
                  "제작",
                  "월",
                  "일"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": "바람열매 흔들통 제작 중 첫 네 개의 제작은 9월 10일",
                "action_expression": null,
                "matched": true,
                "reason": "same_clause_target_and_action"
              },
              "state_expression": "완료한 부분이다",
              "state_kind": "done",
              "claim_scope": {
                "extent": "part",
                "quantity": 4,
                "total": null,
                "unit": "개",
                "part_label": "첫",
                "expression": "첫 네 개"
              },
              "state": "done",
              "observed_state": "done",
              "reason": "scoped_body_state_assertion",
              "fit": {
                "status": "unknown",
                "scope_relation": "part_of",
                "reason": "partial_claim_does_not_decide_whole"
              }
            }
          ],
          "excluded_evidence": [],
          "reason": "scoped_body_state_observations"
        },
        "requirement_fit": {
          "status": "unknown",
          "evidence": [
            {
              "clause": "바람열매 흔들통 제작 중 첫 네 개의 제작은 9월 10일 완료한 부분이다",
              "scope": {
                "target_terms": [
                  "바람열매",
                  "흔들통",
                  "제작"
                ],
                "explicit_terms": [
                  "바람열매",
                  "흔들통",
                  "제작",
                  "월",
                  "일"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": "바람열매 흔들통 제작 중 첫 네 개의 제작은 9월 10일",
                "action_expression": null,
                "matched": true,
                "reason": "same_clause_target_and_action"
              },
              "state_expression": "완료한 부분이다",
              "state_kind": "done",
              "claim_scope": {
                "extent": "part",
                "quantity": 4,
                "total": null,
                "unit": "개",
                "part_label": "첫",
                "expression": "첫 네 개"
              },
              "state": "done",
              "observed_state": "done",
              "reason": "scoped_body_state_assertion",
              "fit": {
                "status": "unknown",
                "scope_relation": "part_of",
                "reason": "partial_claim_does_not_decide_whole"
              }
            }
          ],
          "excluded_evidence": [],
          "reason": "no_scoped_state_evidence"
        },
        "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
      },
      "audit": [
        {
          "doc_id": "Y030",
          "is_gold_document": true,
          "clause": "바람열매 흔들통 제작 중 첫 네 개의 제작은 9월 10일 완료한 부분이다",
          "channels": [
            "target_observation",
            "ranking_state",
            "requirement_fit"
          ],
          "declared_states": [
            "done"
          ],
          "claim_scope": {
            "extent": "part",
            "quantity": 4,
            "total": null,
            "unit": "개",
            "part_label": "첫",
            "expression": "첫 네 개"
          },
          "claim_scopes": [
            {
              "extent": "part",
              "quantity": 4,
              "total": null,
              "unit": "개",
              "part_label": "첫",
              "expression": "첫 네 개"
            }
          ],
          "fits": [
            {
              "status": "unknown",
              "scope_relation": "part_of",
              "reason": "partial_claim_does_not_decide_whole"
            }
          ],
          "alias_checks": [
            true
          ],
          "status": "correct_target",
          "polarity": {
            "declared_states": [
              "done"
            ],
            "reference_action": "completion",
            "reference_states": [
              "done"
            ],
            "status": "matched",
            "reason": "same_attribute_reference_agrees"
          },
          "claim_scope_check": {
            "status": "matched",
            "reference_ids": [
              "EV0094"
            ],
            "reason": "same_explicit_scope"
          },
          "requirement_check": {
            "expected_status": "unknown",
            "actual_status": "unknown",
            "scope_relation": "part_of",
            "status": "matched",
            "reason": "reference_based_requirement_fit"
          },
          "state_alias_status": "matched",
          "channel_scope_checks": [
            {
              "status": "matched",
              "reference_ids": [
                "EV0094"
              ],
              "reason": "same_explicit_scope"
            }
          ],
          "matched_evidence_ids": [
            "EV0094"
          ],
          "matched_business_ids": [
            "B03"
          ],
          "scope": "Business identity and separate declared-state/reference comparison; no universal operation/time truth."
        }
      ]
    }
  }
}
```

## 원자료

- [검사 JSON](../../../PUBLICATION.md#omitted-evidence)
- [후보 설명 원본](../../../PUBLICATION.md#omitted-evidence)
- [진단 JSON](../../../PUBLICATION.md#omitted-evidence)
