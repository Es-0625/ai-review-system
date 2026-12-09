# 저장 결과 독립 감사

**감사 통과** — 저장 자료와 독립 계산의 대조 결과다. 의미 정확성을 보증하지 않는다.

서비스·검색·점수 함수 호출: 각각 0회.

| 방식 | Hit@1 | Hit@3 | MRR | 무정답 오탐 | 실행 실패 |
| --- | ---: | ---: | ---: | ---: | ---: |
| body | 34/60 | 55/60 | 0.740873 | 12/12 | 0 |
| metadata | 32/60 | 51/60 | 0.708234 | 12/12 | 0 |
| improved | 47/60 | 57/60 | 0.873611 | 12/12 | 0 |

정답 근거가 있는 질문의 누락을 포함한 분류:

```json
{
  "reference_tasks": 43,
  "partition_counts": {
    "correct_used": 19,
    "wrong_only": 1,
    "unverified_only": 0,
    "no_evidence": 23,
    "explanation_unavailable": 0
  },
  "partition_ids": {
    "correct_used": [
      "AH001",
      "AH006",
      "AH007",
      "AH013",
      "AH016",
      "AH018",
      "AH019",
      "AH025",
      "AH028",
      "AH029",
      "AH033",
      "AH034",
      "AH037",
      "AH045",
      "AH050",
      "AH057",
      "AH061",
      "AH069",
      "AH072"
    ],
    "wrong_only": [
      "AH027"
    ],
    "unverified_only": [],
    "no_evidence": [
      "AH003",
      "AH004",
      "AH005",
      "AH010",
      "AH011",
      "AH012",
      "AH014",
      "AH022",
      "AH039",
      "AH040",
      "AH042",
      "AH043",
      "AH047",
      "AH052",
      "AH053",
      "AH054",
      "AH055",
      "AH056",
      "AH059",
      "AH065",
      "AH067",
      "AH070",
      "AH071"
    ],
    "explanation_unavailable": []
  },
  "correct_used_rate": 0.4418604651162791,
  "meaning": "Task-level same-business/source evidence use; state, scope and fit correctness remain separate. Wrong-only means no correct-target evidence; unresolved evidence may also be present."
}
```

독립 상태 질문 라벨로 고정한 참조 분모:

```json
{
  "reference_tasks": 36,
  "reference_claims": 74,
  "recalled_claims": 17,
  "missing_claims": 57,
  "claim_recall": 0.22972972972972974,
  "tasks_with_any_recalled": 11,
  "tasks_with_all_recalled": 9,
  "state_verified_claims": 11,
  "scope_verified_claims": 3,
  "fit_verified_claims": 14,
  "scope": "All independently labelled state questions with same-business/action references inside accepted documents, including no emitted evidence. Completion reference identity also requires independently matching explicit scope. Counts are task/reference pairs, not universal annotation completeness."
}
```

| 검사 축 | 독립 집계 |
| --- | --- |
| focus_status_counts | `{"unresolved": 42, "matched": 4, "wrong_target": 2}` |
| used_evidence_counts | `{"correct_target": 56, "wrong_target": 37, "mixed_targets": 0, "unannotated": 0, "not_in_source": 0, "malformed": 0}` |
| polarity_counts | `{"matched": 38, "mismatched": 10, "attribute_mismatch": 0, "conflicting_reference": 0, "unavailable": 45, "missing": 0, "invalid": 0}` |
| requested_scope_status_counts | `{"not_applicable": 22, "matched": 14, "mismatched": 12}` |
| scope_counts | `{"matched": 14, "mismatched": 8, "conflicting_reference": 0, "unavailable": 0, "missing": 0, "invalid": 0, "not_applicable": 71}` |
| requirement_fit_counts | `{"matched": 28, "mismatched": 3, "conflicting_reference": 0, "unavailable": 45, "missing": 0, "invalid": 0, "not_applicable": 17}` |
| requirement_summary_counts | `{"matched": 25, "mismatched": 2, "conflicting_reference": 0, "unavailable": 465, "missing": 0, "invalid": 0, "not_applicable": 84}` |
| state_alias_counts | `{"matched": 93, "mismatched": 0, "not_applicable": 0}` |

원요청 432개(검색 216개), 원응답 432개, 정답 검토 864개 판단을 대조했다.
이전 원본 16554개·보호 코드 63개·새 입력 79개·원출력 743개의 경로·해시·바이트를 검사 전후 확인했다.

기존 시험 663개와 선택한 최종 시험 720개의 ID·원본 로그·선택본 해시·코드 검토 연결을 대조했다. 시험을 새로 실행하지 않았다.

실제 감사 전후 별도 저장 파일 스냅샷: 1550개 → 1550개, 동일 여부 True. 감사 자체 산출물은 이 분모에서 제외했다.

한계:

- Audit pass means stored records, bounded annotation checks and independent calculations agree; it does not mean search or semantic accuracy is perfect.
- Source/business/action, observed state, completion scope, requirement fit, target selection and retrieval are separate axes. Missing, conflicting, unavailable and zero evidence never count as semantic success.
- Reference recall covers authored labelled-state task/reference pairs. It does not certify reference completeness, unrestricted natural language, chronology or arithmetic entailment.
- Pre-freeze abstention, role separation and single execution are established by preserved records, not OS isolation or proof against unrecorded external activity.
- PDF decoding supports only the generated one-font Identity-H/ToUnicode/TJ subset; it is not a general renderer.
- No service/evaluator/scoring imports, network calls or search reruns. SQLite opens read-only with immutable mode and query_only.

세부 계산·원문 대응·실패 이력은 같은 이름의 JSON에 보존했다.
