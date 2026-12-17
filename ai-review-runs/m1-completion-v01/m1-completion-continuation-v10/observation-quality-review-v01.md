# Observation policy v02 — independent code quality review

**Ready for component integration: With fixes.** Two Important correctness issues require correction before integration. No Critical or Minor issue is raised. The prior specification PASS and frozen v02 evidence remain unchanged.

Paths: `W = <WORKSPACE>`; `R = W/ai-review-implementations/m1-integration-v01/records/m1-v01`; `O = R/wholeflow-observation-quality-v02`; `O1 = R/wholeflow-observation-quality-v01`.

## Strengths

- Policy, observation, ordered reconstruction, dependency capture, scheduling and reporting have distinct responsibilities. The component leaves original product adoption/render/delivery gates intact, retains legacy stopping without policy, and initializes independent slots from original case input.
- Reconstruction uses original bridges and validators. Version-bound reader adapters capture their counterpart dependencies, and the observer has a synchronous final preservation barrier.
- B understanding and N05 rows stay separate; unknowns remain null; hold notices are not final reviews. Tests exercise actual local controller flows with synthetic transport, original-validator replay and final-control mutation. Failure records are retained.

## Important — OBS-QUALITY-01: required generation evidence can appear uninvoked or zero

**Location:** `O/observer.mjs:62–64`; original audit behavior at `R/wholeflow-conversation-audit-proposal-v03/audit.mjs:21,28–31,70,77`.

The observer accepts every `not_invoked` audit row and accepts `verified/completed` rows without requiring the appropriate call count. The original audit supports incomplete executions; its labels alone do not establish a complete final-review observation.

Read-only memory overlays reproduced:

| Exact case | Change | Returned result |
|---|---|---|
| Saved D11 baseline, terminal turn | Set `adapter_invocations=0`, remove `transport_ref`, rebind outcome/monitor/conversation descriptors | valid / violation / blocked; terminal generation becomes not_invoked; measured calls 5 → 4 |
| Same D11 baseline | Retain raw output but consistently set generation event/bridge/wire/outcome dispatch and call counts to zero | valid / violation / blocked; terminal generation remains verified/completed with 0 actual and 0 simulated calls |
| Frozen synthetic candidate repeat 1 | Remove first F01 `artifacts.call`, rebind outcome/monitor/conversation descriptors; use its exact bound policy and saved synthetic current control | valid / violation / blocked; **next=true**; simulated calls 7 → 6 |

The historical baseline replays correctly retain next=false, but their observation validity is still incorrect. The synthetic case proves that this gap can grant independent-case continuation despite missing required intermediate evidence.

**Minimal fix:** derive the required role set from actual turns, routes and reviews at the observation boundary. Require each applicable generation/mandatory-meaning/routing role exactly once with completed receipt-bound evidence and mode-correct accounting: live actual=1/simulated=0, simulation actual=0/simulated=1. Reject required missing/not_invoked roles and zero/inconsistent accounting. Reconcile corresponding product/monitor counts where present; retain the original audit unchanged.

**Normal boundary:** independently rechecked D05 on_hold and D06 out_of_scope in both arms contain generation plus meaning only, each completed with one live call. They remain valid with quality/adoption not_run. Do not require nonexistent optional N05-review or routing roles. Normal simulation actual=0/simulated=1 must remain valid. Add targeted regressions for all three counterexamples and these controls.

## Important — OBS-QUALITY-02: a later async row can invalidate an earlier reported permission

**Location:** `O/report.mjs:24–42,50–51`; cached validity injection at `O/report-base.mjs:60`.

The report stores each completed observation, then awaits later rows. It never rechecks the complete accumulated evidence after the final await. The base report does not revisit routing validation, and line 50 copies the recorded next-case decision into the current field for rows still marked valid.

Using the frozen synthetic evaluation `O1/proof/verify-001/fixtures/case-J6GAHv/execution/records/000077-pair-result.json`, the first row's routing-validation bytes were changed only in memory when the second row observation began. The returned first row was **valid / observation valid / next=true**, with no evidence error. An immediate fresh observer on that same conversation returned **invalid / next=false / EVIDENCE_INVALID**, due to the exact-hash mismatch. The mutation fired once; original disk bytes were untouched.

**Minimal fix:** collect each observation's exact dependency descriptors and the report's evaluation/validation/policy/control dependencies. After the final await, synchronously recheck that set before finalizing current row states and aggregates, with no further await before return. On mismatch, mark the affected current row unavailable/invalid, set next=false and exclude it from valid/comparable aggregates while preserving failure provenance. Keep `recorded_next_independent_case` and `recorded_validation` unchanged. Add the cross-row late-mutation regression.

## Verification and assessment limits

- Reviewed the full local runtime component, test/support sources and relevant original reader contracts, using frozen source comparisons instead of Git. Controller/policy/report/contract copies and all seven original test/helper sources are byte-identical to v01; the base-report delta is limited to schema admission and injected validity.
- Independently hashed all 1,385 final snapshot files: before/after/current hashes match. Runtime 144, support 21, named data 414 from eight roots, original 336 and frozen-v01 1,033 descriptors match. All five final proof descriptors and recorded proof-history summaries match.
- Read the retained final TAP: 81 distinct passes, zero failures/skips/cancellations/todo, ordinary exit 0 and empty stderr. The suite was not rerun. Red 3/23, focused 33/34 and corrected focused 1/1 records remain retained; passing local tests do not cover the two counterexamples above.
- Independent bounded replays used six normal controls, three role-evidence counterexamples and one report mutation plus its fresh observer cross-check. No fixture constructors or implementation/test/proof writers ran. Only this review Markdown and its companion JSON were created. The JSON includes exact source/evidence hashes and reproduction steps.

Fix both issues in a new version and repeat spec then quality review. Future live-driver wiring, scope/expectation data and prompt overlay are later tasks, not defects raised here. Actual model semantics, live behavior and M1 completion remain unverified.

The old actual trial remains CLOSED: 156 planned / 21 valid / 1 invalid / 134 not_run / 102 calls / 0 retries. R3_B=undetermined; user_final=not_run; approval_expanded=false; M1_complete=false.
