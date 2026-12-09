# Independent spec compliance review

**Result: passed after three confirmed evaluator findings were repaired.** No known blocker remains in the reviewed pre-freeze implementation and contract. This does not certify the later held-out evaluation, data provenance audit, or final main-document update.

The reviewer first read PLAN.md and EVIDENCE-CONTRACT.md, then the changed service implementation, independent evaluators, tests, and trial/seal harness. No new holdout, authoring, or new-data contents were read. No development or held-out search comparison was run. All reviewer writes are contained in this folder.

| Finding | Initial behavior and impact | Verified resolution |
| --- | --- | --- |
| S1, P2 — missing requested part total | `scope_validation.relation` treated a claim for “앞 네 대” as the same extent as a request for “열 대 중 앞 네 대”. Correct service `unknown` was rejected and unsupported `supported` would pass. | A missing requested parent total remains unknown. Independent valid and deliberately wrong fit probes both behave correctly. |
| S2, P2 — invalid source extent still verified | A claim scope expression absent from the source produced two invalid scope checks, but two matched condition checks and one matched document summary. | Completion condition verification now requires a matched source-bound scope check. The original invalid scope remains invalid; its condition and document summary are unavailable. The recheck deep-copies emitted output so the independent reference catalog stays unchanged. |
| S3, P2 — unresolved scope conflated with no restriction | An explicit alternative, “앞 네 대 또는 다섯 대”, is intentionally emitted as unspecified/all-null with its expression retained. The evaluator treated it as an unrestricted request and expected support. | The contract and evaluator now distinguish an empty unrestricted request from a nonempty explicitly unresolved request. `request_signature` preserves that difference. Correct unknown is accepted; unjustified support is rejected. |

The initial evidence is preserved without rewriting in `initial-finding-01.json`, `initial-finding-02.json`, and `initial-finding-03.json`. The executable independent recheck and its source hashes are in `recheck_probes.py` and `recheck-01.json`.

| Verification performed by this reviewer | Result |
| --- | --- |
| `test_completion_scope.py` | 46/46 passed, no failures or errors |
| Final `test_requirement_validation.py` | 31/31 passed, no failures or errors |
| Synthetic fix rechecks | 7/7 passed |
| Previous/current `service/doc_service/search.py` | Byte identical |
| `normalize`, `terms`, `clauses`, `is_negative`, `action_set`, `primary_role`, `time_fit` | AST identical |
| `bands`, `lexical_fraction`, and `score` assignments | AST identical |
| Protected freeze file coverage | `scope_validation.py` is included through `code_files()` |

The implementation separates intrinsic `observed_state` and its compatibility `state` alias from per-observation `fit`, top-level `requirement_fit`, and the role-aware ranking `state`. Whole/part and count/unit mismatches stay unknown; direct same-scope polarity remains comparable. Inquiry output preserves observations. Tests cover repeated queries against one quote, same-sentence whole/part observations, conflicts, missing references, exact scope expression containment, alias errors, condition errors, empty evidence, and same-quote/different-scope deduplication.

Only three service modules differ from the previous run: the new completion_scope.py and changes to search_intent.py/search_scope.py. The approved old test expectation change is limited to `IntentTests.test_explicit_partial_and_nonnegative_adverb`'s first assertion, contradicted → unknown. Its original value and rationale are preserved in SCOPE-IMPLEMENTATION.md and the implementation patch record. A separate old test change only relocates its promoted fixture path to polarity-dev; no additional existing expected values were changed in the reviewed diff.

The trial harness preserves exclusive output creation, one holdout-attempt claim including failure, manifest checks, three-arm per-query execution without retries, raw query/limit inputs, owner candidate sets, and code snapshots. This is code review evidence, not evidence that the future trial has completed.

Boundaries remain explicit: the parser is a bounded lexical implementation; target binding, unsupported expressions, event chronology, and annotation completeness are not universally validated. A matched document requirement audit aggregates verified used claims and does not assert unobserved truth. Full original-file preservation, promoted input byte identity, later fresh quality review, frozen evaluation execution, and final main MD are outside this review's completion claim.
