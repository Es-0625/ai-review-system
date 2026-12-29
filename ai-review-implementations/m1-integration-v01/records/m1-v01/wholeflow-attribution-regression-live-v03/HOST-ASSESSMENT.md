# Host assessment draft contract 0.2 — request policy 0.3

The new request includes [meaning judgment scope rules](MEANING-JUDGMENT.md), bound by version, digest and exact text. Facts can remain unknown while their faithful preservation is judgeable. The original 0.2 assessment and four-attribute vocabulary are unchanged. Genuine ambiguity, out-of-vocabulary states and disputed focal judgments still hold. No prior user approval is inferred.

The field-specific [state policy](ATTRIBUTE-STATES.md) is generated from [attribute-policy.json](attribute-policy.json). The actual inbox request includes the same instructions, policy version, and a phase-specific attribute_contract_schema. [attribute-schema.json](attribute-schema.json) describes the determined four-field subobject; it is not the full submission schema. Existing binding, references, meaning-row, readiness and authorization checks remain required.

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
    "schema_version": "F01-ATTRIBUTION-ASSESSMENT-0.2",
    "attribute_policy_version": "F01-ATTRIBUTION-STATES-0.2",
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

For determined B, observed_attributes has exactly authorship, ownership, use_permission, source, with the per-field values defined in ATTRIBUTE-STATES.md. Only authorship admits unspecified. Ownership and use_permission admit not_established; source admits not_established or unlinked_claims_unknown. Read the full definitions: none of these values means denied permission, lack of ownership, or a negative authorship fact. An explicit fact outside this limited vocabulary or genuine ambiguity must be retained as status=undetermined, observed_attributes=null and a public reason; the run holds. Never consult a case-to-answer table or silently convert rejected values.

If a fixed criterion itself appears wrong, include `expectation_issue_pending` inside `assessment` with exactly `status: "pending"`, `public_reason`, nonempty `source_refs`, and nonempty `output_refs`. This preserves a separate concern and holds the run without changing the frozen expectation or scoring it as passed.

A valid pending concern may coexist with a focal `disagreement` or `undetermined` host row. The existing assessment checker validates the concern's shape, binding and actual references before that concern can use the separate pending channel. The published record and original bytes are retained, and the waiter raises `EXPECTATION_ISSUE_PENDING`; the controller preserves the fixed expected criterion and original model comparison in the held report. Missing, malformed or wrongly bound concerns do not become valid pending issues. Ordinary focal disagreement in A and any ordinary disagreement in B still block. Evidence agreement remains unset until every required semantic success check passes.

The producer record is created by the submission writer, bound to the current request and reviewed descriptors. Its identity is supplied by the trusted host and is not independently authenticated. Records are immutable once published. State-contract errors retain the policy version, validation stage, field, received value and allowed values (or fixed value in the checker-only comparison). Old 0.1 assessments are not implicitly upgraded. The original submission is retained before validation, including malformed or rejected completed records. Do not edit a submitted record to turn a failure into a pass. Host token/cost usage is not measured by this connector; no hidden provider call or timeout supplies missing judgment.
