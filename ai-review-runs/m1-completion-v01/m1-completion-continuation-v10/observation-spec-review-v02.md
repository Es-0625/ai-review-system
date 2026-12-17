# Observation policy A v02 — independent specification re-review

**PASS for this local component. No remaining required issue was found in the bounded re-review of OBS-SPEC-01/02/03.** This does not approve report meaning, live execution, R3-B or M1 completion. The v01 FAIL remains unchanged.

`W = <WORKSPACE>`

`R = W/ai-review-implementations/m1-integration-v01/records/m1-v01`

`O = R/wholeflow-observation-quality-v02`

## Three fixes verified

| Prior finding | Actual implementation and original-reader reconciliation | Independent result |
|---|---|---|
| OBS-SPEC-01: intermediate routing trusted saved labels | `O/conversation-integrity.mjs:36-61` reconstructs the exact delivered turn with the original F01/baseline reply bridge, maintains phase ledger and supplied-answer order, invokes original `validateRoutingReview`, and compares request, raw-derived checker, response, delivery, bridge and wire bindings. | Both-arm failed-checker and malformed-raw counterexamples now return invalid and next=false. The original validator still independently rejects the malformed raw response. |
| OBS-SPEC-02: failed candidate review not bound to terminal F01 | `O/conversation-integrity.mjs:20-31,62-115` checks ordered turn identity/history, exact handoff/outcome artifacts, checkpoint and request/revision linkage, actual next input, final pointer, product-derived terminal state/reason, event consumption and orphan counts. Failed review requires the last contributing turn. | Reversed turns, omitted final F01 and cancelled terminal envelope now return invalid and next=false. The unchanged failed-quality fixture remains valid/violation/blocked with next=true only in its explicit synthetic new-evaluation context. |
| OBS-SPEC-03: nested dependencies absent from final barrier | `O/reader-evidence.mjs:14-58` captures exact descriptors through original-reader adapters and returned evidence. `O/observer.mjs:109-119` registers intake and semantic dependencies; lines `147-155` run final synchronous control and the complete registered-descriptor barrier without an intervening await before permission. | All three original first-read mutation cases now stop. Additional baseline meaning-validation and candidate meaning-input mutations at the final control callback also stop with a hash error and next=false; both callbacks were reached after the original checks succeeded. |

The dependency adapters were compared against the pinned original `readBaselineMeaning`, `readBaselineOutcome`, `inspectControl`, `receive`/`inspectReviewEvidence`, `inspectSemantic`, reply bridges, scripted-input and baseline control-continuation readers. The capture includes baseline validation/raw/request/transport/events, semantic actor/request/payload/validation subjects, F01 checker and delivery paths, and authorization/budget evidence. It supplements original validation; it does not replace it with a pass label. The finite adapters remain tied to these exact reader versions.

The reconstructed state mapping agrees with the product: candidate terminal violation is failed/n05_failed, undetermined is on_hold/n05_on_hold, with semantic_blocked notice and blocked adoption. Baseline terminal violation/undetermined remains failed/MEANING_VIOLATION or on_hold/MEANING_UNDETERMINED. Legitimate aligned checkpoints followed by accepted scripted events are retained, rather than applying the terminal-failure rule to every earlier review.

## Evidence and retained behavior

The final proof was read and independently hashed, not rerun:

- TAP has 81 distinct `ok` tests, no `not ok`, and totals 81/81 with fail/cancelled/skipped/todo all zero. Recorded process exit is 0, error null and stderr empty; the plan selects v02 with no test-name filter.
- All 1,385 direct before/after snapshot hashes agree with current files. All five final proof descriptors match `result.json`.
- Runtime 144, test-support 21 and saved-data 414 descriptors from eight named observation roots match. Original 336 and frozen-v01 1,033 descriptors match.
- The seven sources implementing the original 47 regressions are byte-identical to v01. Controller, inspection workers, policy, report, report-base and contract copies are also byte-identical. The additional 34 tests address routing, terminal chronology, final dependency mutation and accepted candidate scripted change.

Direct read-only replays covered eight normal controls and twelve invalid variants. Only process-local read overlays were used; no artifact bytes were changed on disk.

| Normal control | Rechecked result |
|---|---|
| Saved D11 baseline historical diagnostic | valid / violation / blocked; render and delivery not_run; next=false |
| Saved D11 candidate historical diagnostic | valid / provisionally_aligned / accepted; actual render passed, delivery not_run; next=false |
| Correct synthetic failed candidate, new evaluation | valid / violation / blocked; next=true with the existing synthetic policy/control fixture |
| Same synthetic failed candidate, historical diagnostic | valid / violation / blocked; next=false |
| D05 on_hold and D06 out_of_scope, both arms | valid; quality/adoption/render not_run; no final review; next=false in historical mode |

The first ten invalid variants are the exact v01 review counterexamples. Two further mutations occur specifically in the final-control callback, confirming the final barrier rather than only an earlier reader check. Full error-object diffs are unnecessary; the companion JSON retains the exact refs/hashes, concise outcomes and reproduction method.

Other retained boundaries were verified by source comparison and the frozen suite rather than rerunning those tests: B-vs-N05 separation and undetermined denominators, all structural/meaning checks, legacy stop without policy, cancellation/authority/revision/source/transport stops, no downstream reuse of failed product outputs, normal hold notices, and report-side preservation of recorded next-case decisions while current permission becomes false on integrity failure. Baseline accepted scripted-change coverage remains in the unchanged regressions; the new candidate two-checkpoint scripted-change test is test 81 and passes in the final TAP.

## Exact basis and reproduction

| File under O | SHA-256 |
|---|---|
| result.json | 8c84f2c22381d191da95e3095eba9315ca09378a8c8e3078840812bb08e6f296 |
| dependency-manifest.json | 85c9d28e30febc9b24635ca63ab2dab834745a1022f5a4e1c954beaaf4cc174d |
| observer.mjs | e74d7114fa1d40dd1f691dbb1487ab2882e437875fb3c77b3c2a41f6c8333fc3 |
| conversation-integrity.mjs | 0c9a02ec1dc8458e5d0eb13343cc15f1201e8868ec88896a797c94b946a3fa66 |
| reader-evidence.mjs | 7c9590440afd5b8c9e8e3fa44d984a962bb573a29fd0a83f11d0bc2c75b9a88c |
| proof/verify-001/stdout.tap | aa7bf66f24cb91b90facdeb764f5e430a33952d781701dfbed51d4b3ddb17233 |

For the original counterexamples, the exact embedded program in `observation-spec-review-v01.md` (SHA-256 `e237b7f70a14b36594b582e7d880e3744b46a369997bf0d9e17231ed7ed91a77`) was executed through Node standard input with only its observer import changed from `resolve(O,'observer.mjs')` to `resolve(R,'wholeflow-observation-quality-v02/observer.mjs')`. Its `O` fixture directory remains v01, preserving exactly the same original refs and counterexamples.

For the final-control check, the same named synthetic evaluation `R/wholeflow-observation-quality-v01/proof/verify-001/fixtures/case-J6GAHv/execution/records/000077-pair-result.json` supplied each arm's repeat-1 row, policy and saved synthetic current-control snapshot. The callback first replaced only the overlay bytes of the target baseline `semantic_review.artifact -> validation_ref` or candidate `semantic_review.ai.request_record -> data_artifact`, then returned the unchanged snapshot. Both callbacks ran; both observations failed the final exact-hash check. The JSON contains each target's original descriptor. No fixture constructor or test suite was invoked.

Only this new review Markdown and JSON were created. Implementation, v01 review, proofs and historical trial are unchanged. The closed trial remains 156 planned / 21 valid / 1 invalid / 134 not_run / 102 calls, with no retries or resumption. No model/auth/probe/live prepare/execute/publication occurred during this review. Future driver/prompt/expectation wiring and live proof remain separate work; they are not prerequisites for this component PASS.

R3_B=undetermined; user_final=not_run; approval_expanded=false; M1_complete=false.
