# Fixed evidence-direction prompt overlay v03

This revision corrects **PO-QUALITY-001 only**: cancellation inside the second `prompt_trace_complete` callback could previously return a successful invocation with a passed selected trace/summary. v03 checks the supplied signal **after each synchronous completion callback**, including the callback after saved-trace readback and before returning success. The existing `currentAfter(ctx,signal)` helper now performs that check at both sites. Only `factory.mjs` changes in production.

On cancellation the call rejects with `CANCELLED`, retaining the original completed response, raw bytes, receipt, usage, and original actual0/simulated1 accounting. The final selected trace and summary are failed. If the cancellation occurs at the second callback, an earlier passed trace had already been written; it is preserved as an intermediate stage, and an appended failed trace becomes the selected final reference. **The trace selected by the final summary is authoritative for the role outcome. An earlier standalone passed-stage trace is not a substitute for that final selection.**

The v02 shared summary rule remains byte-identical: unavailable > failed > not_run/empty > passed. Its specification PASS remains historical. The preserved v02 quality review is CHANGES_REQUESTED and is not rewritten by this implementation. v01's previous FAIL and all old failure proofs remain unchanged. See [SPEC.md](SPEC.md), [HISTORY.md](HISTORY.md), and [RESULT.md](RESULT.md).

## Unchanged API and preservation boundaries

```javascript
import {
  inspectPromptBindings,
  createPromptOverlayFactory,
  readPromptTrace,
  readPromptTraceSummary,
} from './wholeflow-prompt-overlay-v03/index.mjs';
```

- `inspectPromptBindings()` synchronously validates the fixed bindings, source lock/pins and original material/schema/system/full-wire hashes. It returns `{status,bindingRef,sourceLockRef,bindings,block,consumed_refs}`. It grants no live authority.
- `createPromptOverlayFactory(options)` uses the original factory directly and accepts the original options plus required fresh `traceDirectory`: `directory`, `traceDirectory`, `workingDirectory`, `executionMode`, `roots`, `readCurrent`, `readCurrentSync`, `liveAuthorization`, `runtimeSelection`, `localRunnerFactory`. Arbitrary base factory/live runner injection is forbidden.
- `factory({role,arm,turn_index?,turn_id?})` returns `{kind,invoke}`. Role identity is fixed before awaiting original allocation, and missing turn metadata remains null. Input/schema snapshots, exact serialization order, current-control/source checks, signal/events, runtime selection, retry0, and original receipts/counts are unchanged.
- `records()` returns original rows. `traceRecords()` returns the selected `{context,status,trace_ref}` rows by original index. After a final callback cancellation it points to the appended failure, not the earlier passed stage.
- `finish()` returns the original immutable factory descriptor, rejects pending allocation/invocation, and closes allocation/invocation. No original receipt or finish result is rewritten.
- `finishTrace(originalFactoryRef)` requires that exact descriptor, saves and revalidates the separate immutable final summary, and consistently returns it on repeated calls. Missing trace persistence still throws. Summary entries identify the final selected trace for every role.
- `readPromptTrace({ref,roots,expectedContext?,expectedTransportRef?})` returns `{status,trace,consumed_refs}` after current-binding, exact stage, original receipt/raw/source, and known app-server content checks. It validates the specified stage; callers must use the reference selected by the final summary when interpreting the final outcome.
- `readPromptTraceSummary({ref,roots,originalFactoryRef})` returns `{status,summary,consumed_refs}` after original finish/context/control/receipt/count and selected trace validation. Returned dependencies include all consumed fixed source/material and raw/trace/transport refs needed by a later final barrier.

All failed/unavailable/not-run states still block continuation/adoption. Missing/invalid evidence throws. A passed prompt trace establishes transport binding, not semantic quality or user approval. Unknown counts remain null. The caller-original package and original receipts are preserved; distinct original/effective/full-wire stages are not relabeled as each other.

The general evidence block and all original-system/schema/effective/full-wire role hashes are unchanged. It still applies once to N05 generation/meaning and baseline generation/meaning; F01 generation/meaning and answer routing remain unchanged. Original M07 policy0.5, all product/observation/scope/meaning policies, schema versions, and approval semantics are unchanged.

## Local evidence and remaining work

The new red uses untouched v02 with the original factory/transport and an explicit authored local runner, passing the same real AbortSignal that the second completion callback aborts. No response or trace is relabeled. Its `completion-observation.json` records the reproduced signal-aborted/passed result. v03's focused three tests cover second callback cancellation, first callback cancellation, and normal two-callback success, including raw/count preservation, final trace selection, repeated finishTrace, and actual reader agreement.

The final fixed suite runs retained73 tests against v03 plus these three regressions:76. Historical passes are not added. Every new proof has exact source snapshots, command/count fixed before execution, authentic TAP/stdout/stderr/exit, after/current hashes, local invocation journal, and synthetic fixture origin labels. No actual model/auth/probe/live runtime/prepare/execute/publication occurs. Live-shaped receipts are authored read-only fixture data.

`preservation/before.json` binds24 snapshotted v02 source/test/build/document files,15 named v02 proof/preservation refs and its57 final sources; it also carries bounded v01 source21/proof38/final-source55 refs and original39 dependencies. No old proof or generated fixture trees were copied. Separate quality provenance preserves the original English JSON finding and original question-mark-corrupted Markdown, plus the documentation-only UTF8 supplement when available. Old files are never rewritten.

Independent specification recheck and quality re-review remain pending. Controller/worker/environment/plan/permission/source/proof/slot/report/prepare/execute integration remains separate. It must pin the complete v03 component including pins across process starts, compare fixed plan refs, select each exact final summary/trace, and include every consumed reference in the final continuation/report barrier. The local source lock does not replace this external integration. Actual live behavior and semantic effectiveness remain unverified.

`R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`. The old trial stays closed; earlier D10/D11/M03 scope and failures are not expanded or regraded.
