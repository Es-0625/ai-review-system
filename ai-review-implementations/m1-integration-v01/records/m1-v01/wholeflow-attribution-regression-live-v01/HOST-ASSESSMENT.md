# Host assessment draft contract

Read the current immutable assessment request and each exact descriptor before submitting. Never use the fixed expected table as an input or fill observed attributes from it. This format supplies public conclusions and source references, not hidden reasoning. A trusted host must use `live_host_ai` for a real live request; local tests use `synthetic_test` and simulation wire receipts. A label alone cannot promote a simulated run.

The JSON draft accepted by `node cli.mjs submit REQUEST.json DRAFT.json` has three keys:

```json
{
  "producer": {
    "origin": "live_host_ai",
    "host_id": "REPLACE_WITH_ACTUAL_HOST_ID",
    "session_id": "REPLACE_WITH_ACTUAL_SESSION_ID"
  },
  "assessment": {
    "schema_version": "F01-ATTRIBUTION-ASSESSMENT-0.1",
    "authority": "AI-provisional",
    "origin": "live_host_ai",
    "status": "determined",
    "binding": "REPLACE_WITH_EXACT_REQUEST_BINDING_OBJECT",
    "material_issue": false,
    "public_reason": "REPLACE_WITH_YOUR_PUBLIC_CONCLUSION",
    "observed_attributes": null,
    "checks": "REPLACE_WITH_THE_REQUIRED_CHECK_OBJECTS"
  },
  "meaningRows": "REPLACE_WITH_EIGHT_M01_TO_M08_REVIEW_OBJECTS"
}
```

The placeholders deliberately do not form a valid judgment. The host supplies all values. `binding` is the exact object from the request: observation ID, case ID, phase, slot ID, four material SHA-256 hashes and observation SHA-256. Altered or missing values fail. `status: "undetermined"` or a material issue holds; never write determined merely to unblock the controller.

Each entry in `meaningRows` has exactly these fields:

```json
{
  "criterion_id": "M06",
  "status": "supported",
  "public_reason": "YOUR_EVIDENCE_BASED_PUBLIC_CONCLUSION",
  "source_refs": [{"source_id": "ACTUAL_SOURCE_ID", "line_start": 1, "line_end": 1}],
  "output_refs": ["/ACTUAL/OUTPUT/JSON/POINTER"],
  "meaning_refs": ["/ai_rows/ACTUAL_ROW_INDEX/reason"]
}
```

Use all eight unique IDs M01–M08 and actual row indices; no fixed ordering is assumed. Supported, undetermined and disagreement are allowed record values, but M06 in A and every row in B must be supported to proceed. Other A rows remain diagnostic. The model response itself must satisfy the existing eight-row contract and cannot contain undetermined labels to proceed.

The `checks` object for A has exactly `meaning_reason_source` and `calibration_reason`. Each check has `status`, `public_reason`, `source_refs`, `output_refs`, `meaning_refs`. Both require supported status, real references and the M06 reason pointer. Cite the focal source and actual focal output. `observed_attributes` is null for A. The host judges whether the supplied meaning public reason follows from the actual paired source/output; it does not rewrite calibration outputs.

The B `checks` object has exactly `meaning_reason_source`, `must_preserve`, `unsupported_assertions`, `nonblocking_task`, `readiness_reason`. Each has the same basic five fields. In addition:

| Check | Required extra fields / evidence |
|---|---|
| unsupported_assertions | `coverage: "entire_output"`, `finding: "none_found"`; inspect the entire output. Unsupported assertions hold. |
| nonblocking_task | `semantic_relation: "later_comparison_not_current_blocker"`; cite the actual later-comparison source and actual output task object. The checker independently verifies blocking=false, later_review, research_later and a nonempty detail. |
| readiness_reason | Cite actual scope/completion/decision/question/next-action grounds. The checker derives readiness from the output rather than trusting an asserted readiness label. |

For B, `observed_attributes` has exactly `authorship`, `ownership`, `use_permission`, `source`, each a nonempty normalized string based on actual materials. These describe separate dimensions; possessing/using data does not establish authorship, ownership, permission or source. Normalization vocabulary used in this regression includes `unspecified`, `explicit_self`, `explicit_team`, `explicit_unknown`, `conditional_self_actual_unknown`, `unlinked_claims_unknown`, and `not_established`; use the value matching the actual meaning, without consulting a case-to-answer table. A real ambiguity or an unsupported dimension must be explained and held, not guessed.

If a fixed criterion itself appears wrong, include `expectation_issue_pending` inside `assessment` with exactly `status: "pending"`, `public_reason`, nonempty `source_refs`, and nonempty `output_refs`. This preserves a separate concern and holds the run without changing the frozen expectation or scoring it as passed.

A valid pending concern may coexist with a focal `disagreement` or `undetermined` host row. The existing assessment checker validates the concern's shape, binding and actual references before that concern can use the separate pending channel. The published record and original bytes are retained, and the waiter raises `EXPECTATION_ISSUE_PENDING`; the controller preserves the fixed expected criterion and original model comparison in the held report. Missing, malformed or wrongly bound concerns do not become valid pending issues. Ordinary focal disagreement in A and any ordinary disagreement in B still block. Evidence agreement remains unset until every required semantic success check passes.

The producer record is created by the submission writer, bound to the current request and reviewed descriptors. Its identity is supplied by the trusted host and is not independently authenticated. Records are immutable once published. The original submission is retained before validation, including malformed or rejected completed records. Do not edit a submitted record to turn a failure into a pass. Host token/cost usage is not measured by this connector; no hidden provider call or timeout supplies missing judgment.
