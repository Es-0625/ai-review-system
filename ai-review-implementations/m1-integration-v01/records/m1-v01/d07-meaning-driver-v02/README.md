# D07 focused identical-pair meaning driver v02

This separate version corrects one initialization audit gap in v01. Preparation metadata and the independently pinned original schedule are read inside separate failure boundaries. A missing/malformed preparation record or changed schedule stops before any dispatch and persists `execution/initialization-failure.json`. A separately trusted frozen plan or original schedule supplies all 18 `not_run` rows when available. If neither ledger is trustworthy, `schedule_metadata.status=unknown`, `planned` and `not_run` counts are null, slots are empty, and mode/freeze remain null. Actual and simulated calls for that failed execution are known zero because no transport was invoked. The collector reads either failure form without pretending that an unknown schedule is a complete 18-slot result.

All of v01 is preserved in place. Only its 12 implementation/input files were copied; its run histories were not copied. `v01-preservation-before.json` records all 4,778 v01 file hashes and links its implementation manifest and genuine 25-test proof. The v02 local suite verifies that snapshot before and after, alongside the original 113 external source/evidence bindings. Four added initialization tests use new owned run records; the schedule fault tests redirect an owned execution-module copy to an owned schedule copy and never change external originals. They remain local simulation/failure records.

This isolated driver evaluates the fixed six original input/output pairs exactly three times, in the previously declared 18-slot order. It generates no reports and has no full-156 launch path. Each observation uses a fresh ephemeral thread. The original report bytes, prior raw judgments, scoped user approvals, policy implementation and runtime selection are read-only.

The policy API is imported from `../d07-meaning-policy-v01/index.mjs`. The checker is a separate import and receives the original slot ID, arm and exact original bytes. Its approved values never enter the model request. All new judgments remain AI provisional. U01 requires root review of the reasons against the existing six proposal permissions; there is no repeat user confirmation request or automatic whole-M07 approval. U02 covers only two original R3 observed-target fields; U03 only four R1/R2 future intent/proposal fields. Requirement targets have no user-answer override.

The prepare command exclusively claims a new run, creates the six prepared requests and shared materials, records permission and current-control bindings, verifies the fixed source pins and completed local proof, then freezes their hashes. No runtime or authentication is accessed in prepare. The prior policy 53-test proof is checked as saved evidence, not rerun. Thirty-one reachable old dependencies were compared to the old 732-file manifest when the new 113-file source/preservation pin set was assembled; no full old formal suite is claimed here.

The standalone probe uses `wholeflow-dispatch-proposal-v01/runIsolatedAppServer` and `wholeflow-environment-proposal-v07/inspectEnvironmentEvidence` directly. It creates no model turn, must confirm zero dispatches, effective `gpt-6.2-astra` / `xhigh` / `default` / `n02_openai`, isolated authentication, no tools or instruction sources, owned process close and temporary-home cleanup. This probe is bound to the final run freeze; the earlier preliminary probe cannot be reused. Execution rechecks its receipts and the current controls before dispatch.

Run these commands in this directory. Every proof and run name must be new. A failed attempt remains immutable and cannot be resumed or retried automatically.

```powershell
node run-local-checks.mjs NEW_PROOF_NAME
node driver.mjs prepare actual18-001 --proof local-checks/NEW_PROOF_NAME
node driver.mjs preflight runs/actual18-001
node driver.mjs execute runs/actual18-001
node driver.mjs collect runs/actual18-001
```

The first command performs only local synthetic tests. The next command prepares and freezes. `preflight` accesses the selected installed runtime and private authentication snapshot but dispatches no model call. `execute` makes up to the fixed 18 meaning calls only after that fresh probe passes. Stop on a failed command and inspect its new record. No call-time or whole-run budget cap is added: time, tokens and any reported charge are recorded. Unreported values remain null.

`control.json` is the one mutable run record. Preserve all its binding fields and set `command` to `none`, `pause` or `cancel`, or set `authorization_revoked` to `true`. Pause/cancel/revocation terminate the owned pending transport and stop the remaining slots. There is no automatic resume. Ctrl+C/SIGTERM is forwarded through an AbortSignal to the owned transport, never a global process kill. A 50 ms monitor reads only the small current control/permission records. Full immutable hashes are checked at async boundaries before runtime access/spawn/turn dispatch, after the call, and before final adoption. A transient control state must remain present until observed; this is file polling, not a durable external event queue.

Meaning mismatches continue the planned repeated observations. Structural/reference invalidity, transport unavailability, unknown dispatch counts, changed source/permission/control bindings or invalid receipts stop future slots and record `not_run`. Exact JSON is parsed without repair, including rejection of duplicate keys. N05 and the low-level owned transport preserve raw input/output, wrapper instructions, protocol observations, receipts and usage independently of success. Failed or partial output is retained. Counts distinguish planned, attempted, valid, invalid, unavailable and not_run. Model-call counts come from observed `turn/start` dispatch; unknown remains null. A process spawn or environment probe is not a model call.

Every known scheduled slot has an immutable checkpoint. `execution/summary.json` contains exact pair/repeat field comparisons, separate requirement/observed/future/verdict fingerprints, and repeat stability only within each original's three valid observations. `execution/U01-root-review.json` exports permission reasons for the root. `collect` is read-only and reconstructs the summary from hash-bound checkpoints and raw valid judgments, or from the explicit pre-dispatch failure state when no trusted schedule is available. It cannot grant approval. `next_stage_ready` remains false pending root review and a separate next-stage decision; `user_final=not_run`, `approval_expanded=false`, `R3_B=undetermined`, `M1_complete=false` are invariant.

For an explicitly synthetic run:

```powershell
node driver.mjs prepare-simulation simulation-001
node driver.mjs preflight runs/simulation-001
node driver.mjs execute runs/simulation-001
node driver.mjs collect runs/simulation-001
```

Simulation replays the preserved prior judgments as fixture bytes through the real N05 receipt writer. Its records are labeled synthetic, actual calls are zero, and it cannot be promoted to a live run. The CLI exposes no arbitrary runner injection. The programmatic simulation option only chooses a fixed fault fixture for local boundary tests. Tests write fresh versioned records under this directory and never modify external sources.

The public APIs are exported by `driver.mjs`: `prepareRun({name, executionMode, proofDirectory})`, `preflightRun({runDirectory, signal})`, `executeRun({runDirectory, signal, simulation})`, and `collectRun({runDirectory})`. A live prepare requires the exact current implementation's completed fixed-suite proof. The local runner strictly requires all 29 declared tests (the original 25 plus four initialization boundaries), normal exit, complete TAP counts and no failures, skips, cancellation or todo. Existing destinations are rejected before any overwrite. New code edits require a new local proof and a new prepared run.

No actual runtime probe, model call, publication or commit is performed by implementation or local testing. Natural-language truth, usefulness, source permission interpretation, full-156 readiness and M1 completion require later review beyond this driver's structural and scoped-field results.
