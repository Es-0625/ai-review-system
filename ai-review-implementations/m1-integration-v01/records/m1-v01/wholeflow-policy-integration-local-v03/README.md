# Wholeflow U04 integration local v03

Local technical validation passed. This work did not prepare or start the 156-conversation execution and did not issue a meaning-adoption record. Independent specification review, then quality review, remain required.

The original twelve import adapters now use POLv03. A discovered adoption-boundary incompatibility required two separately authorized files in `wholeflow-n05-policy-runtime-proposal-v01`: an exact policy model-view inspector and an otherwise unchanged workflow adapter. Original generation prompts and original core files remain unchanged. The inspector checks the entire reconstructed payload, the explicit policy version, original raw bytes and receipts; it has no legacy fallback. `provider.mjs` describes all eleven actually excluded metadata paths.

| Proof | Fixed cases | Result | Scope |
|---|---:|---|---|
| `proof-003` | 55 | 55 passed, normal exit 0 | Existing baseline/conversation/controller/reporter/inspection/environment/dependency cases |
| `../wholeflow-n05-policy-runtime-local-v01/proof-001` | 11 | 11 passed, normal exit 0 | Separate predeclared payload, policy, original raw and receipt boundaries |
| `../wholeflow-dispatch-coupling-local-v03/proof-001` | 3 | 3 passed, normal exit 0 | Candidate seven roles, baseline five roles, pause after F01 meaning |

No skipped, cancelled or TODO cases; no automatic retry. Failed proof-001 (50/55) and proof-002 (54/55), their raw TAP and source snapshots remain intact. The first exposed the old core projection equality. The second was one stale test expectation for accepted_request request_id/turn_id: the independent expected copy now removes only those keys, checks every other field exactly, and verifies both IDs remain unchanged in the original saved input. Product code did not change after proof-002. The 55-case list was never reduced or expanded.

The runtime manifest contains 130 exact files: actual imports, original POL materials reads, four N05 plan reads and the dynamic F01 rules JSON. It excludes test/checker/raw records. Every file is bound by an actually passed plan. The eight-role proof reuses the same 55-case execution for conversation/controller/inspection/environment, uses the new coupling proof, and reuses unchanged accounting12/dispatch10/factory6 proofs. Their fifteen original plan source entries were resolved against each original base and verified by exact path, SHA256 and byte count. The eleven-case companion is explicitly bound to conversation and controller. Old F01 eight and C13 one checks retain their old64 proof; they were not rerun.

Original files: 24,736 preserved, including the old twenty product files, prior local failures and full file sets. Both new failed runs preserve 7,620 files. The live D07 run was excluded from immutable preservation. Formal09 was re-inspected against the unchanged original core and original records: this does not certify the new adapter and does not mean 2,108 tests were rerun.

From `<WORKSPACE>`, root can independently re-run only read-only checks:

```powershell
node "ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-u04-local-proof-v01/verify-readonly.mjs"
```

This calls inspectFormalCore, inspectSourceManifest and inspectLocalChecks, and additionally checks exact plan paths and the separate boundary proof. It writes nothing and starts no model, probe or tests.

Only after independent reviews and a valid root-owned actual18 adoption record, the future commands are:

```powershell
node "ai-review-implementations/m1-integration-v01/records/m1-v01/prepare-u04-wholeflow-v01.mjs" --meaning-adoption "<WORKSPACE>\ai-review-runs\m1-completion-v01\m1-completion-continuation-v03\meaning18-adoption-v01.json"
node "ai-review-implementations/m1-integration-v01/records/m1-v01/execute-u04-wholeflow-v01.mjs"
```

These scripts were syntax checked only, not executed. Preparation checks the exact root adoption, reconstructs actual18 from raw checkpoints, requires 18 valid / 27 matched / six stable groups and the root U01 reason review, and preserves all 26 cases / 156 scheduled positions / four R02 confirmations. Execution rechecks prior source evidence, creates a fresh environment proof, then runs the fixed schedule and saves the new report. Runtime selection is explicit from d07-runtime-observation-v01/selection.json. Budget remains record_only, whole deadline null, automatic retries zero; the first invalid/unavailable outcome leaves later positions not_run.

Model/probe calls: zero. R3-B remains undetermined, user_final not_run, approval_expanded false and M1_complete false. `handoff.json` and `artifact-inventory.json` contain exact descriptors and the reusable review paths.
