# D07 fixed meaning driver v04

This new version uses policy-v03's corrected model view and the unchanged exact combined D07 U01–U04 scope. Six original input/output pairs are evaluated three times in the unchanged 18-slot order. Nine approved field positions produce 27 comparisons, derived and checked from the frozen approval rows and schedule. Slot counts and field-comparison counts are separate. No new report is generated. Applicability semantics remain those of policy-v02.

All 36 previous lifecycle/scope/binding regressions remain, adapted only to the new version and dependencies. Local simulations have no model path. The success fixture applies checker-side expectations only to synthetic returned bytes; a U04 fault records three mismatches while completing all 18 observations. Known execution metadata is omitted from the model view; original source citation/lineage identifiers and substantive content remain, so this is not complete anonymization or perfect arm blinding. No oracle, approval answer or prior M07 assessment is inserted into live model input. The policy's `model-view-audit.md` records the exact projection paths.

Public APIs in `driver.mjs`: `prepareRun`, `preflightRun`, `executeRun`, `collectRun`, plus the strict TAP gate and suite constants. Preparation is single-use and freezes exact sources/materials, policy proof, driver proof, original pairs, requests, permission and control contract. Both proofs must come from the complete fixed suites with real normal Node test exits and matching current file hashes. Driver proof is required for live preparation. It cannot be replaced by a simulation or fake launcher.

Runtime is sequential with a fresh thread per slot, no automatic retry/resume, and record-only time/cost. Semantic disagreement is recorded and all 18 slots continue; invalid structure, unavailable transport, changed bindings or controls stop later slots. Unknown dispatch counts remain null. Raw receipts, partial failures and every attempted/not-run checkpoint remain. Hash-bound initialization can reconstruct 18 not-run rows; if neither preparation nor independent schedule is trusted, it records unknown schedule/mode/freeze rather than inventing them.

`source-pins.json` is rebuilt from recursive static imports, literal URL reads, and explicit prompt/schema/material/approval/proof read edges in `dependency-bindings.mjs`. Missing bound material fails the exact dependency-set check. Owned runner/tests/docs/manifest are separately bound by the implementation snapshot. The old runtime's executable/auth checks remain at live probe/dispatch time. Broad previous generated runs are only in the separate preservation manifest, never swept into runtime inputs. Old policy-v01/v02 and driver-v02/v03, including all success/failure/actual records and the completed 63/36 proofs, are checked unchanged. New live preparation requires the policy-v03 66-test proof and this driver-v04 36-test proof with matching current hashes; old proofs cannot substitute.

Local-only commands from this directory:

```powershell
node build-manifests.mjs
node run-local-checks.mjs proof-001
```

The builder is exclusive. Each local proof retains invocation, exit code, strict TAP, stderr and preservation receipts. Prior failed records stay in their original version folders; any new failed attempt is retained in this folder. Proofs accept the TAP summary `# todo 0` but reject real SKIP/TODO result directives.

After independent spec and quality reviews, root may explicitly run the existing CLI sequence below. These commands have not been executed by this implementation task:

```powershell
node driver.mjs prepare actual18-001 --proof local-checks/proof-001
node driver.mjs preflight runs/actual18-001
node driver.mjs execute runs/actual18-001
node driver.mjs collect runs/actual18-001
```

Preflight is a fresh owned environment probe; execute is the actual fixed model run. Each step checks the frozen bytes and current controls. Collect is read-only and reconstructs raw judgments, scoped checks, fingerprints and denominator. New AI judgments remain provisional. U01 reason comparison, independent spec/quality reviews and further M1 work belong to root. `user_final=not_run`, `approval_expanded=false`, `R3_B=undetermined`, `M1_complete=false` remain; this driver cannot automatically launch full156 production.
