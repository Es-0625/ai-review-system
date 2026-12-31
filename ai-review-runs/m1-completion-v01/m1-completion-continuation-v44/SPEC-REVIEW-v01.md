# C44 independent specification review

**Verdict: SPEC COMPLIANT for the frozen guarded local authorization-linkage scope.** Critical: 0; Important: 0; Minor: 0. No implementation change is required by this specification review. Quality review and parent final acceptance remain separate steps.

This verdict does not certify actual evaluation readiness, semantic correctness, current runtime availability, a full production proof, or M1 completion. It is tied only to the exact candidate below.

| Reviewed artifact | SHA-256 | Bytes |
| --- | --- | ---: |
| IMPLEMENTATION-HANDOFF-v01.json | `07d59cfbf5800691f58af646bc429017fb3d206054d1349e11865b225539f290` | 152061 |
| STATIC-SOURCE-green-v01.json | `83dc81e188cc4e209784716d189d6c65160022c696ff3d45acab92a3960e7d16` | 27560 |
| P/source-manifest.json | `595f0c9f611d37bb63491efa7df6bf5dffdd7132ae6140862ac208f6ba3808d6` | 193600 |

Path aliases used below: `C44` is this report's directory; `P` is `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-authorization-boundary-v01`; `N` is its sibling `wholeflow-meaning-boundary-v01`. Named historical components are siblings of P unless prefixed `candidate/`.

## Findings and evidence

The substantive fix is in `P/controller/routing-hold-policy.mjs:28`. It validates the current coordinate schema and `plan` shape, runs real preparation/probe inspection and the current evaluation-grant validator, compares the complete active plan, and binds the permission's original message/quote/source kind to the grant. `P/preparation.mjs:54` checks approval, bounded authority, quote provenance and every current binding; `P/evaluation-binding.mjs:7` checks the separate probe-result record. The old STAGE validator was neither relaxed nor replaced in its original location.

The final harness calls real `prepareRun`, protected `prepareSafeEvaluation`, `bindPrepared`/`inspectBound`, and `inspectExecution` (`C44/authorization-boundary.test.mjs:49`, `:64`, `:70`; `P/runtime/prepare-safe-evaluation.mjs:18`; `P/controller/runner.mjs:39`). Routing and grant validation are not substituted. The positive test reaches the full controller inspection with 26 cases and the fixed 156 schedule.

The loader's exact allowlist contains only the four approved evidence seams (`C44/authorization-fixture-preload-v01.mjs:12`, `:22`). The fourth source slice is hash-pinned and contains only private `runtime()`; actual `inspectFormalCore` and `inspectFrozen`, candidate/test inventories, stored proof collection and report gates remain real (`wholeflow-controller-proposal-v10/preflight.mjs:11`; `candidate/acceptance-v02/pipeline.mjs:30`). Historical runtime replay is clearly labeled as not current runtime verification.

The raw red at `C44/red-connected-v02/stdout.tap:14` records ATTRIBUTION actual versus STAGE expected, with `inspectGrant` and the routing gate in its stack. Its routing source snapshot equals N byte-for-byte. Earlier missing external harness snapshots were acknowledged rather than reconstructed; that limitation is not attributed to the completely pinned final runs.

## Saved test evidence independently checked

| Final saved run | Tests | Result |
| --- | ---: | --- |
| green-connected-v04 | 17 | 17 pass; 28 intended negative-gate receipts |
| affected-regressions-v01 | 72 | 72 pass |
| simulation-regressions-v02 | 7 | 7 pass |
| production-rejection-v02 | 2 | 2 pass |
| Total distinct test names | 98 | No failures, skips or todos; empty stderr |

The 28 gate receipts comprise 13 current linkage/control rejections and 15 evidence-adapter rejections. Wrong plan/source/local proof/probe, old coordinates, missing approval/quote, inconsistent permission identity, pause, cancellation and withdrawn authority fail at asserted intended gates (`C44/authorization-boundary.test.mjs:78`, `:101`, `:113`). Final guard receipts show no forbidden attempts. The guard hooks process, network and authentication reads for the exercised code (`wholeflow-attribution-preflight-v01/tests/no-model.mjs:4`); the connected process invokes inspection, not evaluation or dispatch.

All per-run 88-file source snapshots validate. Every final run matches current P bytes. Final connected and production rejection each have six complete prelaunch harness/runner/loader/adapter/guard snapshots plus postlaunch unchanged receipts (`C44/run-local-node-v01.py:15`, `:22`, `:39`). The final no-seam production-rejection process confirms that synthetic proof and old N readiness cannot prepare P (`C44/production-proof-rejection.test.mjs:12`, `:20`).

## Preservation and limits

The independent audit performed 107 read-only checks with zero failures. It hashed explicit descriptors, compared frozen source and harness snapshots, parsed saved raw TAP and gate receipts, compared original control bytes, and checked only the selected binary's existence. No suites, model, runtime or probe were rerun. The audit details, each original-descriptor comparison, and all 28 recorded gate stacks are in `spec-review-v01/audit-result-v01.json`, `spec-review-v01/original-preservation.json`, and `spec-review-v01/negative-gates.json`. No auxiliary audit failure occurred.

All 715 unique old descriptors remain unchanged. Exactly 88 owned files exist in P outside its new execution namespace: 18 changed and 70 byte-identical. Cases, ledgers, schedule, repetitions, expectations and policy/prompt meaning are preserved; the relevant binding changes are identity-only rebases. All six synthetic run controls equal their original paused/unauthorized snapshots, with no model-evaluation or report directory. C43's recorded `actual_model_calls` remains `null`.

The selected runtime binary remains absent. No replacement was searched for or selected. The focused contract explicitly leaves full proof/cold CLI evidence pending (`P/runtime/local-check-contract.json:2`); inherited evidence is not fresh readiness. `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, `closed_trial_resume=false`, and automatic retries 0 remain intact. Current formal runtime verification, full source-specific frozen proof, applicable fresh preflight and separately authorized exact execution binding remain future gates.

The companion `SPEC-REVIEW-v01.json` records the requirement-by-requirement findings, inspected core-file pins, exact raw-result pins and remaining scope limits. No original/product file, frozen helper or existing record was modified by this reviewer; no GitHub write was performed.
