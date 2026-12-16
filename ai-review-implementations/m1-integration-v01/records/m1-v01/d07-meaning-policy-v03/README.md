# D07 meaning policy v03

The applicability guidance from policy-v02 is unchanged and is evaluated before necessity, intent, and proposal. This version removes known execution provenance from the separate judge model view. Model-facing candidate/baseline instructions, rubric, and schema descriptions retain shared semantic guidance. Schema constraints, first-action/exact-quote guards, requirement independence, and classification rules remain unchanged. Natural-language applicability is an AI judgment; local checks prove structural relationships, source bindings and material consistency only.

Checker-side approval scope binds the six original byte pairs to D07 U01–U04. Nine approved field positions yield 27 comparisons over 18 slots. Only the R3 candidate's three named future-comparison fields were added. U01 reasons still require root review. `user_final=not_run`, `approval_expanded=false`, `R3_B=undetermined`, `M1_complete=false` remain.

APIs are unchanged: `index.mjs` exports judge preparation/validation/materials; `baseline-contract.mjs` remains the separate fullflow hook. `checker.mjs` separately exports `checkScopedExpectations`, `readScopedExpectations`, and `inspectScopeCounts`. The judge input builder never imports the checker. Known execution metadata is omitted; original source citation/lineage identifiers, including source_id_map, remain. Original content/schema can still identify an arm. No expected answers, approval oracles or prior M07 judgments are added. See `model-view-audit.md` for exact paths and history handling.

Local commands from this directory (no model/probe calls):

```powershell
node materialize.mjs
node build-manifests.mjs
node run-local-checks.mjs local-checks/proof-002
```

Materialization and manifest creation are exclusive; existing differing artifacts are refused. The fixed local suite is 66 tests: the previous 63 plus three model-view provenance cases. Strict TAP accepts the `# todo 0` summary and rejects actual result-line TODO/SKIP directives. Each proof binds current implementation files and retains raw output, launch code, material checks, and before/after preservation. Both initial failed regression attempts remain in `local-checks/initial-red-001` and `initial-red-002`.

`preservation-before.json` hashes every file of old policy-v01/v02 and driver-v02/v03, including success/failure/actual records and the completed 63/36 proofs. `source-pins.json` contains exact import/read dependencies and relevant source-scoped approvals, independently inventoried rather than copied from the old driver. No old generated run was copied into this version. Old proofs cannot satisfy the new current-code/count checks.

Implementation and local verification are pending independent root spec review, then quality review. No new actual calls or full156 production are performed by this package.
