# D07 fixed meaning driver 0.5

Driver 0.5 binds policy 0.4's future-proposal clarification to the unchanged six original byte pairs, 18-slot order, three repeats and nine checker-side approved field positions (27 comparisons). It does not generate new original reports. Its preparation, control, transport, receipts, validation, accounting, stop behavior and collection algorithms are inherited from driver 0.4; only the version/policy/proof dependency bindings and local proof bookkeeping change. The model view and checker expectation values remain unchanged.

`driver.mjs` retains `prepareRun`, `preflightRun`, `executeRun`, and `collectRun`. `prepareRun` generates model-view requests from the original pairs. During execution `runSlot` calls `prepareMeaningRequest` again and verifies those bytes and current materials against the freeze. `collectRun` does not call `prepareMeaningRequest`: it reads raw judgments, receipt/checkpoint evidence, original pairs and scoped counts; revalidates structure, scoped checks and fingerprints; and compares the reconstructed summary. Collection is read-only and cannot establish that a new request was regenerated.

Current runtime selection is explicitly read and frozen from `../d07-runtime-observation-v01/selection.json`; preflight and every dispatched slot pass that selection to the inherited runtime. No stale `INSTALLED_RUNTIME` selection is substituted by this driver. The local implementation does not probe or execute the selected binary or access authentication. Root must freshly validate the current environment before any actual run.

The fixed 36 local cases keep their names, order and scenarios. Only policy import/material paths are rebound. Simulations have no model path: synthetic 27/27 success and U04-negative 24/27 fixtures check accounting/continuation behavior, not new model accuracy or user approval. The live-proof negative test only records a failed test preparation without dispatch; no actual18 run is prepared. All newly created test runs are local fixtures.

The new policy 66-case proof and this driver 36-case proof must be complete real Node exits, not fixture launchers or old-version proofs. Source pins include recursive imports, literal reads and explicit dynamic prompt/schema/material/proof/original/scope reads, including simulation dependencies. The exact dependency set is checked. `fixed-suite-plan.json` freezes case names, command and pre-test owned source snapshots. Prior runs/proofs are referenced in place, never copied into this version. Previous policy 0.1–0.3 and driver 0.1–0.4, including completed actual18 and failed snapshots, are separately preserved. Historical transport files are hashed only for preservation, without interpreting or copying their contents. Authentication files are not read.

The fixed proof is `local-checks/proof-001`; its summary records the observed outcome. Evidence accepts normal real Node exit 0 with exactly 36 passes, zero fail/cancel/skip/TODO and unchanged dependencies, implementation and old files. `source-snapshots/proof-001` was captured before the proof. `implementation-manifest.json`, `proof-manifest.json` and preservation manifests are current-version records. No unchanged-source retry is used to obtain a pass.

Read-only verification from this directory:

```powershell
node proof-tools.mjs verify
node --input-type=module -e "import {inspectPolicyProof,inspectLocalProof} from './checks.mjs'; console.log(JSON.stringify({policy:inspectPolicyProof().summary.status,driver:inspectLocalProof('local-checks/proof-001').summary.status}));"
```

The first command validates exact case order, captured source bytes, original preservation and current proof. The second uses the runtime's current proof gates. Neither reruns tests or starts a model/probe. Creation order is preservation inventory → current source-pins → proof-tools capture → one run-local-checks invocation → proof-tools finalize, after the current policy proof exists.

Fresh threads, sequential execution, automatic retry 0, no automatic resume and `time_and_cost_policy=record_only` remain. Semantic disagreement continues the predeclared 18 observations and blocks adoption; invalid structure, unavailable transport, changed bindings or control stops later slots. Unknown dispatch counts stay null. Final driver `next_stage_ready=false` remains. This implementation has actual calls 0, probes 0, no new actual18 preparation/execution, and no full156 preparation/execution.

Independent spec review followed by quality review belongs to root, then current environment/transport preflight and a new fixed18 run if those gates pass. Old driver-0.4 actual18 remains preserved and adoption-blocked; these local fixtures do not replace it. Rebinding the already reviewed fullflow 14-product/130-source, 55/11/3 and CLI-10 artifacts is a separate post-adoption task. U01 reason review and all remaining M1 checks also remain with root. `user_final=not_run`, `approval_expanded=false`, `R3_B=undetermined`, `M1_complete=false`.
