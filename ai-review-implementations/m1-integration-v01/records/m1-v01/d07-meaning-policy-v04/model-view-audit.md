# Known metadata projection

Policy 0.4 inherits policy 0.3's execution-metadata projection without a behavioral change. Only future-proposal guidance is clarified in policy 0.4; applicability, classification, requirements, assessment structure and structural validators remain unchanged. All original input/output bytes remain read-only and are checked before producing a separate model view. The public APIs and accepted input schema requirements are unchanged.

The audit inspected the actual six original payloads and their candidate ModelInput/F01Output/AIStatus/UserStatus and baseline BaselineInput/BaselineTurn schemas. Projection is by known field path, never a recursive word/path scrub.

| Model-view location | Treatment |
|---|---|
| Input top-level request_identity, source_binding, request_id, turn_id | Continue omitting execution metadata |
| Actual response top-level request_identity, input_sha256, request_id, turn_id | Continue omitting execution metadata |
| n05_input.upstream_review.ai.request_record, response_record, subject_sha256 | Omit opaque artifact descriptors and subject hash; retain status and reason |
| n05_input.upstream_review.user_final.record, subject_sha256 | Omit opaque artifact descriptor and subject hash; retain status and reason |
| n05_input.accepted_request.request_id, turn_id | Omit execution identities; preserve base_revision and every substantive request/decision/handoff field |
| baseline_context.baseline_input.prior_turns[].turn_id, output_sha256 | Omit wrapper execution identity/hash; preserve history order and delivered_question_ids |
| baseline prior_turns[].raw_output_text | Only if it parses as an exact schema-valid BaselineTurn, render that envelope without request_id, turn_id, input_sha256. All substantive values remain. Unknown prose and other JSON examples remain exactly unchanged; no nested text reinterpretation. |

The fullflow baseline adapter applies the same baseline-input view. Its top-level input_sha256/output_sha256 remain required response-binding values under its unchanged contract; they are not path/case/arm/repeat labels. Original full-byte receipts and checker/execution-side references stay outside the judge view.

Original sources, source text, source IDs, source locators, source_metadata, source_id_map including origin_request_id/origin_revision, and first-action strings remain intact. Those identifiers express source citation and lineage. Text resembling request_id, record_ref, a run path, or a case ID is never removed from substantive source/reason/handoff text. Thus the accurate limit is: known execution metadata is omitted while original citation/lineage identifiers remain. This is not complete anonymization or a guarantee that arm cannot be inferred from original content/schema. No approval answers or prior M07 judge outputs are inserted.

The three inherited model-view regressions cover all six actual outgoing payloads and immutable original bytes, preserved citation maps and action strings, metadata-looking substantive prose, upstream statuses/reasons and request conditions, both focused/fullflow history views, and unstructured/non-BaselineTurn JSON history. The previous 63 checks remain; the fixed suite is 66. No additional model-view case or implementation change is introduced in policy 0.4.

Historical policy-0.3 `../d07-meaning-policy-v03/local-checks/initial-red-001` retains the first failing regression attempt, including a test's wrong fullflow argument object. That same old folder's `initial-red-002` corrected the test call to the existing API and demonstrated all three failures before implementation; neither failure record is overwritten or copied. Only a complete current-version fixed suite can supply a new live preparation proof.

The old policy-0.3 first full suite (`../d07-meaning-policy-v03/local-checks/proof-001`) retained 64/66 passing tests and two failures: the history helper incorrectly gave strictParse a string although its existing API requires UTF-8 bytes. Its evaluator failure snapshot was reconstructed after the event with a one-line restoration and matched the recorded source hash; it was not a contemporaneous capture. Policy 0.4 retains the corrected `strictParse(Buffer.from(raw, 'utf8'))` code byte-for-byte from policy 0.3; duplicate keys remain rejected and retained as unrecognized history. The successful old `proof-002` is historical evidence only. The separate policy-0.4 proof and its pre-execution owned source snapshot do not overwrite it.
