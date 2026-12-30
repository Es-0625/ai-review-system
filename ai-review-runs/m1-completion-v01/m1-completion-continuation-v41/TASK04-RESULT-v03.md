**Task4 quality correction implemented; independent narrow specification recheck and quality re-review remain required.** The final fixed four-file run is 105/105, exit 0, with empty stderr and two clean no-model guards. N is frozen at 40 source files and 175 external pins. This document supersedes the implementation handoff only; it does not replace either independent review.

The quality P1 was false attribution of historical AI evidence: exact P03 references accepted D03 rows. The new wrapper now validates the declared historical meaning family and its exact input/output pair, derives the original family's rows, and rejects caller `aiRows` that differ. It never silently replaces or normalizes those rows. Only after these checks does it call the unchanged `compareCheckpointExpectations(args)`. Every original comparator result field is retained; the wrapper adds only `meaning_evidence_binding`.

Candidate F01 uses the explicitly supplied saved `meaningRequestRef` and raw `meaningRef`, checked by the original `validateReviewResponse`. Baseline uses the original `readBaselineMeaning` with explicitly supplied `roots` and `executionMode`; its historical rows are `assessment.understanding`, not review verdicts. The added binding reports the exact consumed references, family and row location. Its status concerns provenance validation only: `semantic_approval=not_run` and `execution_authority=false`.

**Preserved verification.** Counts are separate runs, not additive:

| Run | Result | Purpose |
| --- | --- | --- |
| `task04-green-003` | 87/87 | First Task4 full proof, unchanged |
| `task04-fix-green-002` | 97/97 | Baseline ownership and D16 slot correction, unchanged |
| `task04-quality-red-001` | 34/41; 7 failures; exit 1 | Foreign/changed rows, pair/family/missing evidence, and absent binding metadata |
| `task04-quality-green-001` | 41/41; exit 0 | Focused historical provenance correction |
| `task04-quality-green-002` | 105/105; exit 0 | One final four-file regression on frozen source |

The RED's five negative tests failed because the old wrapper did not throw; two positive controls reached the original comparison but had no new binding metadata. The distinct outer N05/inner F01 control remained valid. Final tests retain the real P03 historical mismatch and independent applied match, exact real baseline understanding, foreign D03 row rejection, changed rows, wrong pair/family, missing/stale request, explicit reader context, baseline verdict rejection, and separate nested subjects. All previous baseline ownership, D16, scoped confirmation and no-model tests remain.

**Exact final runner.** Run from `<WORKSPACE>`. The label below already exists and must not be rerun or overwritten. The helper intentionally creates exclusive directories; any future justified check needs a new unique quality label. Root `task04-green-004` remains unused.

```powershell
python -X utf8 '<WORKSPACE>/ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK04-QUALITY-FIX-CHECK-v01.py' run task04-quality-green-002 all
```

The saved result records the actual command, cwd and environment. It preloads the original `wholeflow-attribution-preflight-v01/tests/no-model.mjs` and uses `--test-isolation=none --test-reporter=tap`. The fixed files are `tests/policy.test.mjs`, `tests/f01-binding.test.mjs`, `tests/prompt-wire.test.mjs`, and `tests/expectations.test.mjs`. Final result: result.json (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01/local-checks/task04-quality-green-002/result.json`); stdout (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01/local-checks/task04-quality-green-002/stdout.log`); stderr (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01/local-checks/task04-quality-green-002/stderr.log`). The result descriptor is SHA-256 `10954701a75d67014e4ec4a9e450be832a6b37a9a0eabb29aa6b688f80f0cd3d`, 24384 bytes.

Both guard descriptors are retained in the final result and v03 pins: Task4 guard (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK04-task04-quality-green-002-data/task04-no-model-guard.json`) and final guard (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK04-task04-quality-green-002-data/no-model-guard.json`). Both record zero forbidden attempts, model calls, probes and retries. Saved old live transport counters are historical evidence, not calls performed by these local readers.

**Exact change scope.** Since the quality review, only six N files change: `checker/expectations.mjs`, `tests/expectations.test.mjs`, `dependency-files.json`, `profile.json`, `source-provenance.json`, and `source-files.json`. No new product file is added. The 41 additional external pins cover the already existing historical family readers and saved fixture evidence; all prior 134 pins remain. There are 49 distinct direct external imports, unchanged. The historical validation source list contains 42 pinned files; this does not claim complete production closure.

The quality-before snapshot preserves 40 sources, 134 dependencies and 18 handoff/review/reproduction documents in short numbered paths. The additional evidence snapshot preserves 65 overlapping evidence/source rows. Previous source/dependency snapshots, original 49/68/3 groups, protected four, first REDs, 87/97 proofs, spec v01 NOTPASS/v02 PASS and quality v01 NOTPASS/reproduction remain unchanged. These overlapping preservation groups are not summed. Applied/scoped JSON, original cases, original comparator and helper, Task2/3 behavior, current policy files, report and baseline execution-binding helper are unchanged by this correction.

**Task5 API handoff.** The comparison remains a checker/report sidecar. Production wiring, controller authority, current-policy replay and final closure are not implemented here.

```js
compareHistoricalExpectations({
  arm, caseData, checkpointIds, input, output, aiRows,
  caseRef, schedule, scheduleRef, inputRef, outputRef, meaningRef,
  meaningRequestRef, // required only for candidate F01 historical evidence
  roots, executionMode // required only for baseline historical evidence
});
```

For candidate F01, collect `meaningRequestRef` from the saved meaning record, not a guessed adjacent/latest path. `meaningRef` continues to identify raw F01 meaning. Vendor validation of old evidence permits the existing additional policy field; it does not replace Task5's separate `validateBoundReview` for current F01 executions. For baseline, `meaningRef` identifies the existing `out.semantic_review.artifact`; pass the original allowed artifact roots and saved execution mode to the unchanged reader. Do not substitute raw baseline review verdicts, N05 review verdicts or an arbitrary array.

Missing/stale refs, wrong pairs/families, invalid original validator records or differing caller rows throw a descriptive provenance failure before historical comparison. Do not downgrade a submitted contradictory record into success. There is no legitimate empty-AI-evidence success contract in the original report path. When a historical subject is genuinely unavailable, Task5 must retain its reason explicitly and omit that historical comparison; `buildExpectationReport` with absent/null `historical` records `no_bound_historical_subject_supplied`, zero eligible fields and a null historical rate. Supplied invalid historical data is rejected rather than silently omitted.

The added `historical_expectations.meaning_evidence_binding.consumed_refs` must be included in final replay. Candidate refs include exact input/output/request/raw meaning. Baseline refs additionally include the result, raw assessment, request, validation, bridge, real wire and events actually read. The wrapper's original result fields, `explicit_field_comparisons`, and the separate applied `field_comparisons` stay separate. An outer N05 applied pair and inner F01 historical pair at the same slot/checkpoint may legitimately differ; no blanket ref equality is imposed.

The prior applied API remains `compareAppliedExpectations({slot,checkpointIds,inputRef,outputRef,output,meaning,executionBinding})`. Eligible baseline fields require `executionBinding={execution_directory,conversation_ref,factory_ref,outcome_ref}`, validated through owned saved slot directories, exact active checkpoints, exact outcome/pair, bridge, factory role/turn, wire and live source receipt. Its consumed refs remain at `field_comparisons[].execution_binding.consumed_refs`. Missing/stale/wrong ownership yields `not_evaluated`, actual null, eligible 0 and null rate. Saved ownership is distinct from current execution authority and old semantic approval.

D16 report observations retain the previously corrected candidate N05 run/slot identity guard. New outputs inherit no old three-field interpretation. Historical and applied denominators, mismatches and exclusions remain independent; zero eligible means `not_evaluated`/null. Scoped approvals require their exact old subject and remain limited to the original fields.

No model/probe/auth/network/Git/publish operation, approval expansion, Task5 implementation or natural-language accuracy claim occurred. `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, and `closed_trial_resume=false` remain unchanged.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
