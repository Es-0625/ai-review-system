# D02/P02 next-run checker alignment

DONE for this bounded local implementation. Independent spec review, then quality review, remain pending. No real prepare, environment, probe, authentication or model action occurred; actual-v01, actual-v02 and actual-v03 remain absent.

Exactly three checker-only paths change in each new case, derived directly from the original wholeflow-materials-v01 case: `/provenance/original_checkpoints/0/scope`, `/schedule/checkpoints/0/mandatory_semantics/1/description`, and `/mandatory_semantics/1/description`. The explicit scope is unclear, and both STATE descriptions now identify the current checker expectation and contain scope unclear. STATE is index1; SOURCE index0 remains unchanged. Every other byte is preserved. Exact old supported descriptions remain in original cases and the entire preserved v01 implementation/proofs. These new copies are next-run checker revisions, not historical truth or new user approval.

F01-RULES-0.7 `/scope_rules/0..2` requires a concrete work target/action for supported. Both initial inputs explicitly leave the task unchosen. The P02 expression confirmation pins the old complete case hash; its new plan ref therefore uses `P02-confirmation-continuity.json`. This retains the original wording, scope and user-message source, explicitly identifies its checker-only derivation and grants no new user or output approval. P01/P03/P04 plan confirmation refs are unchanged. All four original confirmation refs are retained in metadata.

The real unchanged `inspectPlan` accepted v04: 26 cases, original order, 156 positions, schema and sources unchanged. A pinned checker boundary verifies exact whole-object three-pointer derivation, original approval terms, historical D02-only confirmation and permitted plan delta before runtime selection. Prepare rechecks after asynchronous selection; execute rechecks after asynchronous meaning adoption. The 132 runtime files, source manifest, runtime proof and exact meaning-adoption boundary are unchanged. The wrappers retain record_only, null whole deadline, zero retries, first-failure stop and all final156 guards.

Local evidence: `proof/green-001` passed 42/42 with exit 0, no skipped/todo/cancelled cases and unchanged source bindings. It comprises 2 real comparator regressions, 10 alignment/invariant checks, 2 actual comparator STATE-row checks and 28 sealed entrypoint checks. `proof/red-001` retains two newly reproduced failures showing v01 explicit unclear still emitted active supported STATE prose. The old v01 40-pass suite and original red2 remain preserved, not re-executed or counted fresh. P02 comparator testing reuses D02 raw solely as a deterministic fixture; it is not observed P02 output or semantic approval. Later comparison fixtures are synthetic.

Fresh 42 proves the exact v03 wrapper/gate bytes listed in `result.json:fresh_proof_bound_entrypoints_and_gate`. Existing 89 and contract26 proofs are reused under their original scope and are not counted as fresh or as proof of the new gate. The read-only supplementary command below verifies the fresh proof, every explicit source binding and current wrappers/gate/plan before real preparation. Root must complete spec then quality review and freeze that verification for the upcoming run. This supplementary verifier is bookkeeping bound in the frozen source list before the suite; its later standalone read-only execution is not an additional test among the 42.

Bounded preservation checked 362 explicit original/runtime files. The earlier 65,826-file preservation proof is referenced without another tree scan. Historical run remains 17 valid / 1 invalid (D09 baseline) / 138 not_run, 85 calls, D02 original supported mismatch retained; no resume, repair, stitching or retrospective pass. `user_final=not_run`, `approval_expanded=false`, `R3_B=undetermined`, `M1_complete=false`.

Test 31 retains the inherited title "accepts exact v03"; its code reads metadata.next_plan and actually inspects the exact v04 plan. The frozen test source, metadata and source bindings identify that artifact. This label has no effect on verification and is preserved with the executed proof.

Review files: `result.json`, `changed-files.json`, `alignment-metadata.json`, `preservation-after.json`, `scenario-index.json`, and the frozen local plans/stdout/source snapshots. No commit or publication was performed by this implementer.

After independent reviews pass, run from `<WORKSPACE>`:

```powershell
node "<WORKSPACE>\ai-review-implementations\m1-integration-v01\records\m1-v01\wholeflow-d02-expectation-alignment-v02\verify-handoff.mjs"
```

Only after that read-only verification passes, root may prepare the fresh fixed run:

```powershell
node "<WORKSPACE>\ai-review-implementations\m1-integration-v01\records\m1-v01\prepare-baseline-contract-wholeflow-v03.mjs" --meaning-adoption "<WORKSPACE>\ai-review-runs\m1-completion-v01\m1-completion-continuation-v06\meaning18-adjudicated-adoption-v01.json"
```

Only after actual prepare passes and its coordinates are checked, root may execute once:

```powershell
node "<WORKSPACE>\ai-review-implementations\m1-integration-v01\records\m1-v01\execute-baseline-contract-wholeflow-v03.mjs"
```

These last two commands are handoff instructions; neither was run here. Do not reuse an existing actual directory or rerun an attempt automatically.
