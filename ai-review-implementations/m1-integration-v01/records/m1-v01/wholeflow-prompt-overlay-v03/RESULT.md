# v03 final-callback cancellation result

**DONE_WITH_CONCERNS — PO-QUALITY-001 is corrected locally; independent specification recheck and quality re-review remain pending.** The only production delta is three exact edits in `factory.mjs`: move the signal check into `currentAfter(ctx,signal)` and pass the same snapshot signal at both completion sites. The check therefore also runs after the second synchronous callback and before a successful response can return.

The fresh final suite against v03 passed **76/76**, exit0, stderr0 bytes, fail/cancelled/skipped/todo0, signal/error null. It executed **37 authored local-runner invocations and 0 actual model calls**. Retained73 boundary tests were run against v03 together with three new completion-cancellation tests; historical passes were not counted as fresh evidence. The59 frozen source/test files, their byte snapshots, and their pre/post/current hashes all match.

Evidence: final plan (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v03/proof/final/plan.json`), authentic TAP (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v03/proof/final/stdout.tap`), final result (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v03/proof/final/result.json`), stderr (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v03/proof/final/stderr.txt`), local journal (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v03/proof/final/local-call-journal.jsonl`), preservation baseline (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v03/preservation/before.json`), and final readcheck (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v03/final-readcheck.json`). Each authored completion case also saves a `completion-observation.json` with signal state, rejection/code, selected trace/summary, original receipt/counts, and consumed references.

The new red uses **untouched v02 plus the original factory/n05 transport in simulation**. Its second completion callback aborts the actual supplied signal then returns allowed control. v02 returns success and saves a passed selected trace/summary despite the aborted signal, so the expected rejection assertion fails. This fresh reachable-path failure and its one local dispatch are preserved under `proof/red-v02-cancel`; no response/trace was relabeled.

The focused3/3 and final suite show v03 rejects callback2 and callback1 cancellation with `CANCELLED`, preserving the original completed response/raw/receipt and actual0/simulated1. Callback2 appends and selects a failed trace after an earlier passed stage has already been saved. **That earlier passed stage remains historical; the final summary selects the failure and is authoritative for the role outcome.** Repeated `finishTrace()` and the actual summary reader agree. Normal success with two allowed callbacks remains passed. The existing mixed unavailable/factory-failure rule remains unchanged and passes its retained regressions.

Recorded final command, run from this component directory:

```powershell
$env:OVERLAY_EXPECTED_TESTS='76'
node tools/run-proof.mjs final tests/overlay.test.mjs tests/lifecycle.test.mjs tests/live-shaped.test.mjs tests/summary-status.test.mjs tests/completion-cancel.test.mjs
```

`proof/final` is single use and immutable. The suite was not rerun after completion. The subsequent readcheck authenticated source/proof/preservation data, exact factory delta, and fixed bindings only.

Preservation passed for v02 source snapshots24, named proof/preservation refs15, and final sources57; v01 source refs21, proof refs38, and final sources55; original39 global dependencies; prior specification reviews; and the original quality review plus its later documentation-only UTF8 supplement. The supplement did not exist at task start and is bound separately in quality-review-supplement.json (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v03/preservation/quality-review-supplement.json`). It changes no finding, technical verdict, or test result. v01 FAIL, v02 specification PASS, and v02 quality CHANGES_REQUESTED remain historical and unmodified.

All other owned production files are byte-identical to v02, including `contract.mjs` and `trace.mjs`. The general block, original-system/schema/effective/full-wire hashes, M07 and other policies, APIs, original finish/receipt/count contracts, and shared status derivation remain unchanged. The binding delta is only the owned overlay descriptor path; generated source-lock/pin hashes identify v03 paths and the three exact cancellation edits. No old proof/fixture trees were copied.

No controller/worker/environment/plan/permission/source/proof/report/prepare/execute/publication integration occurred. No actual model/auth/probe/live runtime/network evaluation ran. Later integration must pin the complete component across process starts, select exact final slot summary/trace references, and consume all dependencies in the final barrier. Actual live behavior and semantic effectiveness remain unverified. `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false` remain unchanged.

See [README.md](README.md) for unchanged APIs and final-stage interpretation, [SPEC.md](SPEC.md) for the bounded correction, and [HISTORY.md](HISTORY.md) for preserved red/green/final history.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
