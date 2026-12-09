# 저장 결과 독립 감사

**감사 통과** — 저장 자료와 독립 계산의 대조 결과다. 의미 정확성을 보증하지 않는다.

서비스·검색·점수 함수 호출: 각각 0회.

| 방식 | Hit@1 | Hit@3 | MRR | 무정답 오탐 | 실행 실패 |
| --- | ---: | ---: | ---: | ---: | ---: |
| body | 30/60 | 45/60 | 0.655734 | 12/12 | 0 |
| metadata | 33/60 | 47/60 | 0.690456 | 12/12 | 0 |
| improved | 47/60 | 54/60 | 0.862361 | 12/12 | 0 |

정답 근거가 있는 질문의 누락을 포함한 분류:

```json
{
  "reference_tasks": 30,
  "partition_counts": {
    "correct_used": 2,
    "wrong_only": 0,
    "unverified_only": 0,
    "no_evidence": 28,
    "explanation_unavailable": 0
  },
  "partition_ids": {
    "correct_used": [
      "AN006",
      "AN039"
    ],
    "wrong_only": [],
    "unverified_only": [],
    "no_evidence": [
      "AN002",
      "AN003",
      "AN005",
      "AN007",
      "AN009",
      "AN016",
      "AN018",
      "AN019",
      "AN021",
      "AN022",
      "AN028",
      "AN033",
      "AN040",
      "AN041",
      "AN042",
      "AN044",
      "AN047",
      "AN048",
      "AN049",
      "AN051",
      "AN052",
      "AN053",
      "AN057",
      "AN060",
      "AN064",
      "AN066",
      "AN068",
      "AN071"
    ],
    "explanation_unavailable": []
  },
  "correct_used_rate": 0.06666666666666667,
  "meaning": "Task-level same-business/source evidence use; state, scope and fit correctness remain separate. Wrong-only means no correct-target evidence; unresolved evidence may also be present."
}
```

독립 상태 질문 라벨로 고정한 참조 분모:

```json
{
  "reference_tasks": 30,
  "reference_claims": 56,
  "recalled_claims": 2,
  "missing_claims": 54,
  "claim_recall": 0.03571428571428571,
  "tasks_with_any_recalled": 2,
  "tasks_with_all_recalled": 1,
  "state_verified_claims": 2,
  "scope_verified_claims": 0,
  "fit_verified_claims": 2,
  "scope": "All independently labelled state questions with same-business/action references inside accepted documents, including no emitted evidence. Completion reference identity also requires independently matching explicit scope. Counts are task/reference pairs, not universal annotation completeness."
}
```

| 검사 축 | 독립 집계 |
| --- | --- |
| focus_status_counts | `{"matched": 8, "unresolved": 33, "wrong_target": 1}` |
| used_evidence_counts | `{"correct_target": 12, "wrong_target": 0, "mixed_targets": 0, "unannotated": 0, "not_in_source": 0, "malformed": 0}` |
| polarity_counts | `{"matched": 8, "mismatched": 0, "attribute_mismatch": 0, "conflicting_reference": 0, "unavailable": 4, "missing": 0, "invalid": 0}` |
| requested_scope_status_counts | `{"not_applicable": 21, "matched": 8, "mismatched": 13}` |
| scope_counts | `{"matched": 2, "mismatched": 4, "conflicting_reference": 0, "unavailable": 0, "missing": 0, "invalid": 0, "not_applicable": 6}` |
| requirement_fit_counts | `{"matched": 6, "mismatched": 2, "conflicting_reference": 0, "unavailable": 3, "missing": 0, "invalid": 1, "not_applicable": 0}` |
| requirement_summary_counts | `{"matched": 6, "mismatched": 2, "conflicting_reference": 0, "unavailable": 496, "missing": 0, "invalid": 0, "not_applicable": 0}` |
| state_alias_counts | `{"matched": 12, "mismatched": 0, "not_applicable": 0}` |

원요청 432개(검색 216개), 원응답 432개, 정답 검토 864개 판단을 대조했다.
이전 원본 21413개·보호 코드 75개·새 입력 65개·원출력 1649개의 경로·해시·바이트를 검사 전후 확인했다.

명시 기준 실행 reports/baseline-02의 기존 시험 793개와 선택한 최종 시험 828개의 ID·원본 로그·선택본 해시·코드 검토 연결을 대조했다. 시험을 새로 실행하지 않았다.

실제 감사 전후 별도 저장 파일 스냅샷: 2963개 → 2963개, 동일 여부 True. 감사 자체 산출물은 이 분모에서 제외했다.

한계:

- Audit pass means stored records, bounded annotation checks and independent calculations agree; it does not mean search or semantic accuracy is perfect.
- Source/business/action, observed state, completion scope, requirement fit, target selection and retrieval are separate axes. Missing, conflicting, unavailable and zero evidence never count as semantic success.
- Reference recall covers authored labelled-state task/reference pairs. It does not certify reference completeness, unrestricted natural language, chronology or arithmetic entailment.
- Pre-freeze abstention, role separation and single execution are established by preserved records, not OS isolation or proof against unrecorded external activity.
- PDF decoding supports only the generated one-font Identity-H/ToUnicode/TJ subset; it is not a general renderer.
- No service/evaluator/scoring imports, network calls or search reruns. SQLite opens read-only with immutable mode and query_only.

세부 계산·원문 대응·실패 이력은 같은 이름의 JSON에 보존했다.
