# 저장 결과 독립 감사

**감사 통과** — 저장 자료와 독립 계산의 대조 결과다. 의미 정확성을 보증하지 않는다.

서비스·검색·점수 함수 호출: 각각 0회.

| 방식 | Hit@1 | Hit@3 | MRR | 무정답 오탐 | 실행 실패 |
| --- | ---: | ---: | ---: | ---: | ---: |
| body | 37/60 | 54/60 | 0.746389 | 12/12 | 0 |
| metadata | 42/60 | 57/60 | 0.824167 | 12/12 | 0 |
| improved | 44/60 | 56/60 | 0.823737 | 12/12 | 0 |

정답 근거가 있는 질문의 누락을 포함한 분류:

```json
{
  "reference_tasks": 30,
  "partition_counts": {
    "correct_used": 17,
    "wrong_only": 0,
    "unverified_only": 0,
    "no_evidence": 13,
    "explanation_unavailable": 0
  },
  "partition_ids": {
    "correct_used": [
      "AJ003",
      "AJ007",
      "AJ018",
      "AJ020",
      "AJ023",
      "AJ027",
      "AJ028",
      "AJ038",
      "AJ040",
      "AJ049",
      "AJ055",
      "AJ056",
      "AJ057",
      "AJ061",
      "AJ063",
      "AJ067",
      "AJ070"
    ],
    "wrong_only": [],
    "unverified_only": [],
    "no_evidence": [
      "AJ015",
      "AJ019",
      "AJ022",
      "AJ025",
      "AJ031",
      "AJ036",
      "AJ046",
      "AJ048",
      "AJ052",
      "AJ054",
      "AJ060",
      "AJ064",
      "AJ065"
    ],
    "explanation_unavailable": []
  },
  "correct_used_rate": 0.5666666666666667,
  "meaning": "Task-level same-business/source evidence use; state, scope and fit correctness remain separate. Wrong-only means no correct-target evidence; unresolved evidence may also be present."
}
```

독립 상태 질문 라벨로 고정한 참조 분모:

```json
{
  "reference_tasks": 27,
  "reference_claims": 58,
  "recalled_claims": 22,
  "missing_claims": 36,
  "claim_recall": 0.3793103448275862,
  "tasks_with_any_recalled": 12,
  "tasks_with_all_recalled": 10,
  "state_verified_claims": 17,
  "scope_verified_claims": 4,
  "fit_verified_claims": 18,
  "scope": "All independently labelled state questions with same-business/action references inside accepted documents, including no emitted evidence. Completion reference identity also requires independently matching explicit scope. Counts are task/reference pairs, not universal annotation completeness."
}
```

| 검사 축 | 독립 집계 |
| --- | --- |
| focus_status_counts | `{"unresolved": 18, "matched": 14, "wrong_target": 3}` |
| used_evidence_counts | `{"correct_target": 64, "wrong_target": 40, "mixed_targets": 0, "unannotated": 0, "not_in_source": 0, "malformed": 0}` |
| polarity_counts | `{"matched": 47, "mismatched": 10, "attribute_mismatch": 0, "conflicting_reference": 0, "unavailable": 47, "missing": 0, "invalid": 0}` |
| requested_scope_status_counts | `{"not_applicable": 15, "matched": 6, "mismatched": 14}` |
| scope_counts | `{"matched": 6, "mismatched": 7, "conflicting_reference": 0, "unavailable": 0, "missing": 0, "invalid": 0, "not_applicable": 91}` |
| requirement_fit_counts | `{"matched": 39, "mismatched": 7, "conflicting_reference": 0, "unavailable": 47, "missing": 0, "invalid": 0, "not_applicable": 11}` |
| requirement_summary_counts | `{"matched": 31, "mismatched": 6, "conflicting_reference": 0, "unavailable": 347, "missing": 0, "invalid": 0, "not_applicable": 36}` |
| state_alias_counts | `{"matched": 104, "mismatched": 0, "not_applicable": 0}` |

원요청 432개(검색 216개), 원응답 432개, 정답 검토 864개 판단을 대조했다.
이전 원본 18125개·보호 코드 68개·새 입력 74개·원출력 755개의 경로·해시·바이트를 검사 전후 확인했다.

명시 기준 실행 reports/baseline-02의 기존 시험 720개와 선택한 최종 시험 765개의 ID·원본 로그·선택본 해시·코드 검토 연결을 대조했다. 시험을 새로 실행하지 않았다.

실제 감사 전후 별도 저장 파일 스냅샷: 1606개 → 1606개, 동일 여부 True. 감사 자체 산출물은 이 분모에서 제외했다.

한계:

- Audit pass means stored records, bounded annotation checks and independent calculations agree; it does not mean search or semantic accuracy is perfect.
- Source/business/action, observed state, completion scope, requirement fit, target selection and retrieval are separate axes. Missing, conflicting, unavailable and zero evidence never count as semantic success.
- Reference recall covers authored labelled-state task/reference pairs. It does not certify reference completeness, unrestricted natural language, chronology or arithmetic entailment.
- Pre-freeze abstention, role separation and single execution are established by preserved records, not OS isolation or proof against unrecorded external activity.
- PDF decoding supports only the generated one-font Identity-H/ToUnicode/TJ subset; it is not a general renderer.
- No service/evaluator/scoring imports, network calls or search reruns. SQLite opens read-only with immutable mode and query_only.

세부 계산·원문 대응·실패 이력은 같은 이름의 JSON에 보존했다.
