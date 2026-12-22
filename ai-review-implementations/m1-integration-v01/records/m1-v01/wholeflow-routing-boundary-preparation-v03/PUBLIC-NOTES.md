# Routing boundary preparation v03

This package creates a reviewable preparation for the existing fixed 26 cases, both arms, three repetitions, and exactly 156 ordered conversations. Original input descriptors, R02 confirmations, case order, and schedule are preserved. The original routing package remains unchanged; the new entrypoints reference its current routing 0.2, hold policy, controller, and report modules.

The prepared plan has `preparation_only: true` and `execution_authority: false`. All authority, live-evaluation, and environment-probe flags in its authorization template are disabled. Preparation coordinates use a distinct schema, contain no executable `args`, and have `executable: false`. Preparation creates no actual directory.

The source closure has 299 files: 287 inherited files and 12 new package source, test, and runner files. Final v03 evidence comprises 37 runtime/preparation-contract tests and 18 end-to-end preparation tests, all 55 passing. The latter consume the genuine completed first-phase proof; the final eight-role proof uses its fresh controller and runtime checks, with unchanged historical roles and additional suites explicitly marked `new_run: false`. Executed source bindings do not claim statement coverage of every source.

v01 passed its original 38 local tests but spec review found missing enforcement of fixed future output paths. v02 passed 46 local tests after adding that guard, but quality review found that an altered `args.runtimeSelection` could differ from the pinned runtime-selection source. Those earlier local passes retain their actual scope; neither is relabeled as final acceptance. The complete v01 and v02 packages remain byte-identical. v03 copied only the 12 own source files and public notes from v02, then regenerated source descriptors, local proofs, and preparation artifacts.

The v02 path guard remains in place. It checks exactly this package's `actual-v01/execution`, `actual-v01/environment`, `actual-v01/control.json`, workspace roots, and formal core root/plan/run tuple. P21 checks the fixed tuple offline; P22?P28 independently mutate those seven fields and verify denial before provenance or authorization access.

The v03 correction binds runtime selection to the exact descriptor for `d07-runtime-observation-v01/selection.json` in this package's fixed source manifest. The guard verifies the bound source bytes and requires `args.runtimeSelection` to equal the normalized `{executable: resolve(source.executable), version: source.version, sha256: source.sha256}`. A caller cannot provide an alternative expected source. Coordinate validation performs this offline comparison before reading the driver or future grant. Future authorized activation passes only the bound source to its existing executable verifier and compares the returned selection before creating outputs. The verifier, which invokes the executable with `--version`, was not called during this work.

P29 checks the fixed normalized selection offline. P30?P37 independently mutate the selected executable, version, executable hash, source path, source hash, and source byte size, or remove the source binding or selected runtime. Each negative checks both the offline guard and coordinate entry. Failing driver/grant getters demonstrate early rejection. The nine added cases plus the 46 existing cases were freshly executed for v03; no positive live activation is claimed.

The v03 pre-fix run is retained as 37 tests: 28 pass and 9 fail for the missing runtime-binding guard. Its source freeze and pre-fix activation bytes are archived separately. v01's initial 20-failure run and v02's 28-test run with 11 pass and 17 fail remain unchanged in their own packages. No failed run is incorporated into final strict evidence as a pass.

P17 and P18 exercise the existing hold-decision function with authored evidence objects. They do not rerun the full H01?H12 evidence chain. The earlier full142 run remains a historical failure (105 pass, 37 fail), and the later hold61 run remains a separate historical pass. Neither is converted into new strict proof or added to the fresh55 count.

Current work performed zero actual model calls, zero positive environment/transport probes, zero real authentication reads, and zero executable-version probes. Positive future activation, current environment readiness, and live evaluation remain **not verified**. Existing closed history remains 30/156 attempted, 29 valid, 1 invalid, and 126 not run, with no resumption or regrading. R3_B remains undetermined, user_final remains not_run, approval_expanded remains false, and M1_complete remains false.

Future activation is implemented in `entrypoint/activate.mjs`, with a fixed new `actual-v01` directory and `entrypoint/execute.mjs` driver. It requires a separately preserved explicit future user authorization, final new proof, exact prepared plan and coordinates, current source manifest, existing preparation-source reference, and meaning-adoption prerequisites. A future grant must use the routing live-authorization schema plus `authorization_stage: explicit_future_activation` and `status: APPROVED_FOR_NEW_PREPARATION`. The disabled template, old grants, and the current instruction to continue local preparation are not such authorization.

Final local commands executed from the workspace root:

```powershell
python -X utf8 ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-routing-boundary-preparation-v03/freeze-source.py
python -X utf8 ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-routing-boundary-preparation-v03/run-checks.py final-runtime-001 runtime
node ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-routing-boundary-preparation-v03/assemble-proof.mjs final-runtime-001 local-proof-phase-a
python -X utf8 ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-routing-boundary-preparation-v03/run-checks.py final-preparation-001 preparation ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-routing-boundary-preparation-v03/local-proof-phase-a/summary.json
node ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-routing-boundary-preparation-v03/assemble-proof.mjs final-runtime-001 local-proof final-preparation-001
node ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-routing-boundary-preparation-v03/entrypoint/prepare.mjs
```

Outputs use exclusive creation. Reusing these names or the prepared directory is deliberately refused. Test mutations use in-memory values or new test-owned fixtures. Original source and history files are read only.

A sanitized public archive is for review and learning. It omits local proof records, prepared artifacts, authorization material, and captured messages. Sanitized paths and bytes cannot serve as local hash-bound execution authority. A runnable environment requires new local verification and separate authorization.
