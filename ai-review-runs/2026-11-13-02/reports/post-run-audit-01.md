# 저장 결과 독립 감사

**감사 통과** — 저장 자료와 독립 계산의 대조 결과다. 의미 정확성을 보증하지 않는다.

서비스·검색·점수 함수 호출: 각각 0회.

| 방식 | Hit@1 | Hit@3 | MRR | 무정답 오탐 | 실행 실패 |
| --- | ---: | ---: | ---: | ---: | ---: |
| body | 32/60 | 50/60 | 0.697011 | 12/12 | 0 |
| metadata | 34/60 | 53/60 | 0.720066 | 12/12 | 0 |
| improved | 44/60 | 52/60 | 0.808955 | 12/12 | 0 |

정답 근거가 있는 질문의 누락을 포함한 분류:

```json
{
  "reference_tasks": 43,
  "partition_counts": {
    "correct_used": 11,
    "wrong_only": 1,
    "unverified_only": 0,
    "no_evidence": 31,
    "explanation_unavailable": 0
  },
  "partition_ids": {
    "correct_used": [
      "AD004",
      "AD014",
      "AD038",
      "AD039",
      "AD040",
      "AD043",
      "AD051",
      "AD052",
      "AD054",
      "AD062",
      "AD066"
    ],
    "wrong_only": [
      "AD037"
    ],
    "unverified_only": [],
    "no_evidence": [
      "AD001",
      "AD002",
      "AD003",
      "AD005",
      "AD006",
      "AD010",
      "AD013",
      "AD015",
      "AD016",
      "AD018",
      "AD019",
      "AD022",
      "AD025",
      "AD026",
      "AD027",
      "AD028",
      "AD029",
      "AD030",
      "AD034",
      "AD041",
      "AD042",
      "AD046",
      "AD049",
      "AD050",
      "AD055",
      "AD058",
      "AD061",
      "AD063",
      "AD064",
      "AD067",
      "AD070"
    ],
    "explanation_unavailable": []
  },
  "correct_used_rate": 0.2558139534883721,
  "meaning": "Task-level same-business/source evidence use; state, scope and fit correctness remain separate. Wrong-only means no correct-target evidence; unresolved evidence may also be present."
}
```

독립 상태 질문 라벨로 고정한 참조 분모:

```json
{
  "reference_tasks": 43,
  "reference_claims": 73,
  "recalled_claims": 12,
  "missing_claims": 61,
  "claim_recall": 0.1643835616438356,
  "tasks_with_any_recalled": 8,
  "tasks_with_all_recalled": 6,
  "state_verified_claims": 8,
  "scope_verified_claims": 6,
  "fit_verified_claims": 9,
  "scope": "All independently labelled state questions with same-business/action references inside accepted documents, including no emitted evidence. Completion reference identity also requires independently matching explicit scope. Counts are task/reference pairs, not universal annotation completeness."
}
```

| 검사 축 | 독립 집계 |
| --- | --- |
| focus_status_counts | `{"wrong_target": 9, "unresolved": 28, "matched": 13, "ambiguous": 1}` |
| used_evidence_counts | `{"correct_target": 37, "wrong_target": 3, "mixed_targets": 0, "unannotated": 0, "not_in_source": 0, "malformed": 0}` |
| polarity_counts | `{"matched": 21, "mismatched": 4, "attribute_mismatch": 0, "conflicting_reference": 0, "unavailable": 15, "missing": 0, "invalid": 0}` |
| requested_scope_status_counts | `{"not_applicable": 19, "mismatched": 16, "matched": 16}` |
| scope_counts | `{"matched": 15, "mismatched": 12, "conflicting_reference": 0, "unavailable": 0, "missing": 0, "invalid": 0, "not_applicable": 13}` |
| requirement_fit_counts | `{"matched": 22, "mismatched": 3, "conflicting_reference": 0, "unavailable": 15, "missing": 0, "invalid": 0, "not_applicable": 0}` |
| requirement_summary_counts | `{"matched": 22, "mismatched": 3, "conflicting_reference": 0, "unavailable": 587, "missing": 0, "invalid": 0, "not_applicable": 0}` |
| state_alias_counts | `{"matched": 40, "mismatched": 0, "not_applicable": 0}` |

원요청 432개(검색 216개), 원응답 432개, 정답 검토 864개 판단을 대조했다.
이전 원본 11306개·보호 코드 50개·새 입력 66개·원출력 1482개의 경로·해시·바이트를 검사 전후 확인했다.

한계:

- Audit pass means stored records, bounded annotation checks and independent calculations agree; it does not mean search or semantic accuracy is perfect.
- Source/business/action, observed state, completion scope, requirement fit, target selection and retrieval are separate axes. Missing, conflicting, unavailable and zero evidence never count as semantic success.
- Reference recall covers authored labelled-state task/reference pairs. It does not certify reference completeness, unrestricted natural language, chronology or arithmetic entailment.
- Pre-freeze abstention, role separation and single execution are established by preserved records, not OS isolation or proof against unrecorded external activity.
- PDF decoding supports only the generated one-font Identity-H/ToUnicode/TJ subset; it is not a general renderer.
- No service/evaluator/scoring imports, network calls or search reruns. SQLite opens read-only with immutable mode and query_only.

세부 계산·원문 대응·실패 이력은 같은 이름의 JSON에 보존했다.
