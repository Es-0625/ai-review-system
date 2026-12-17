# Standalone implementation result

**DONE_WITH_CONCERNS — ready for independent specification review, then quality review.** The standalone fixed prompt overlay and exact trace reader are implemented. Actual controller/runtime/plan/report integration and actual evaluation remain pending. This result is not an approval or M1 completion.

The final frozen suite passed **69/69**, exit 0, stderr 0 bytes, and zero failed/cancelled/skipped/todo tests. It made **32 explicit local-runner invocations and 0 actual model calls**. The 55-file source/test snapshot stayed byte-identical before and after the suite; all 55 snapshot copies and current files were checked again. The bounded 39 original dependency files still match the first original-source baseline. No original component, old trial, source manifest, public clone, or execution entrypoint was edited.

Evidence: final plan (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v01/proof/final/plan.json`), authentic TAP (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v01/proof/final/stdout.tap`), stderr (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v01/proof/final/stderr.txt`), final result (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v01/proof/final/result.json`), local invocation journal (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v01/proof/final/local-call-journal.jsonl`), and current-source/readcheck (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v01/final-readcheck.json`). Local-runner invocations are host observations, distinct from per-receipt simulated dispatch counts; missing observations remain null in the product records. All live-shaped receipt fields are authored synthetic fixtures with explicit origin labels.

The fixed command ran from this component directory:

```powershell
$env:OVERLAY_EXPECTED_TESTS='69'
node tools/run-proof.mjs final tests/overlay.test.mjs tests/lifecycle.test.mjs tests/live-shaped.test.mjs
```

`proof/final` is single use and must not be rerun/overwritten. A later authorized revision needs a new proof label and reviewed sources. This command is the recorded local test command, not a model execution command.

## What changed and what it proves

- The same evidence-direction block reaches the original transport exactly once for all four target roles. The three non-target roles preserve their original wire content. Fixed role/arm/original-system/schema/effective/full-wire bindings derive only from original global materials.
- The wrapper directly imports the original factory. Snapshotting precedes awaits. Current source/material, cancellation, original live runner-injection, current-control, retry0, event, and accounting boundaries remain effective.
- Separate immutable original-system/effective-system/full-wire stages bind the same input and original receipt. The caller-original package and original finish descriptor are not rewritten or relabeled.
- Read-only inspectors reject missing/altered material, schema/order, receipt, wire instructions, raw artifacts, source links, trace, and synthetic app-server invocation/request content. Both successful and failed raw evidence are returned as complete consumed reference sets for later controller/report barriers.
- After-dispatch verification/storage failures retain the original response/raw bytes/receipt/usage/counts. Original baseline adapters v03 and v06 preserve the resulting top-level raw evidence. Unknown counts remain null.
- The wrapper deliberately strengthens original `finish()` lifecycle behavior: pending allocation/invocation blocks finishing, and close blocks new allocation/invocation. `finishTrace()` returns a separate summary and never replaces the original finish record.

## Preserved failures and limitations

All red and prior green runs remain in proof/README.md (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v01/proof/README.md`). They include the original missing-block failure, missing binding API, pending factory allocation at finish, null-count fallback, lost rejected-factory status, and missing persisted raw dependencies in failed-trace readers. Each discovered implementation defect was fixed and covered by the final suite. Historical pass counts are not added together.

The first red used Node's default human reporter; its original stdout is retained despite the `.tap` filename. Subsequent runs explicitly used authentic TAP. Earlier proof plans contain source-hash snapshots; exact source byte copies begin with the failed-dependency red and are included in the final proof. A post-final read-only inline inspection failed due to PowerShell quote stripping before reading/writing files; the diagnostic note (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v01/proof/post-final-inspection-command-error.txt`) records it. A file-based readcheck then passed; the suite was not rerun.

The source-lock/pins scheme is a local fixed-material boundary, not a replacement for the next controller's complete source manifest. Later integration must pin `pins.mjs` and the complete component across process starts, compare plan references to `inspectPromptBindings()`, save the separate summary in each exact slot, reread it before continuation/reporting, and include all consumed references in O4's final barrier. No live authority or environment readiness is created by this component.

No real model request, authentication read, environment probe, actual prepare/execute, full 156-slot trial, publication, or Git operation occurred. The semantic effectiveness of the new wording and any reduction in evidence-direction errors remain unverified. Independent reviews are pending.

`R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`. The closed old trial and existing D10/D11/M03 approval scope are preserved without expansion. README.md (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v01/README.md`) documents the callable API and required next bindings; SPEC.md (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v01/SPEC.md`) documents the exact scope and proof limits.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
