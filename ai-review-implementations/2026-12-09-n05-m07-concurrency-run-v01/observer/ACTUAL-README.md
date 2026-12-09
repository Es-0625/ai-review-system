# Fixed actual comparison connection

This entry is for the approved four-file diagnostic comparison only. The semantic
implementation's protected `actual_execution: not_run_unverified`, R3-B uncertainty,
identity status, M1, future-readiness, expectations and oracle restrictions remain
unchanged. It does not enable a model evaluation or genuine external probe.

`cli.mjs` remains local-only. `actual-cli.mjs` accepts only `preflight` (the default)
and `run`, without paths, flags or caller authorization. Both require the exact
on-disk explicit scope and release; neither changes them. Do not clear inherited
`NODE_TEST_CONTEXT` or `NODE_OPTIONS` to pass a guard.

The read-only preflight writes a uniquely named record and may run the existing
fixed local IPC clock child. It never reserves the actual run. `run` first creates
`records/actual-comparison-session-v01.claim.json` exclusively, then uses the fixed
`records/actual-comparison-session-v01` directory. An invocation, failure or crash
cannot be retried with a new UUID. Reservation, per-cell precheck attempts, launch
requests and observed process spawns are distinct fields. Only observed `spawn`
events count as actual comparison cells.

The order is C01-A1 (1), C02-B1 (4), C03-B2 (4), C04-A2 (1). Each cell launches one
`node --test` parent with the exact same sorted four pinned input paths and all 43
names. There is no test filter, delay, synthetic peer load, retry, replacement,
timeout or force kill in this connection. Existing product guards are untouched.
Every next cell requires passed, complete, closed evidence and its arm's exposure
classification. Exceptions, parse errors and unavailable evidence block later cells.

Planned configuration remains immutable with a null observer PID. Activation saves
a distinct `activated-config.json` whose only configuration change is binding
`observer_pid` to the current process. The claim, fixed path, nonce, planned file
roles, frozen plan, input manifest, helper hashes and Node runtime are revalidated
before spawn and by the preloads. Raw outer logs and the execution record are
saved before auditing. Empty native report inventories mean only
`no_report_observed`; every observed report blocks continuation.

The root owner creates `records/actual-comparison-release-v01.json` after local
validation and independent spec then quality reviews. Required JSON fields:

- `schema_version`: `M07-ACTUAL-COMPARISON-RELEASE-0.1`
- `root`: this exact absolute root; `fixed_plan_sha256`: the frozen plan hash
- `schedule`: `["C01-A1","C02-B1","C03-B2","C04-A2"]`
- `status`: `released_after_local_validation_and_independent_reviews`
- `actual_comparison_authorized`: true; `genuine_probes_authorized`: false;
  `model_evaluation_authorized`: false; `automatic_retries`: 0; `replacement_cells`: 0
- `authority_record`, `request_record`, `scope`, `input_manifest`: `{path,bytes,sha256}`
  for `records/authorization-plan-v01.json`, `records/current-user-request.md`,
  `scope.json` after activation, and `input-manifest.json`, respectively
- `observer_files`: exact `inventoryTree(observer).files` including documentation
- `reviews.local_validation`, `reviews.spec`, `reviews.quality`: each has
  `{path,bytes,sha256,status:"passed"}`; each relative regular record is under
  `records/`, and its parsed JSON must itself contain `status:"passed"`

The original authorization's pending-stage text is retained as history; the release
is the separate activation evidence. Every release-bound file becomes part of the
rolling protection baseline, together with prior input records from earlier cells.

Provider zero is a reviewed, pinned source-control-flow inference. The selected
fixtures use explicit simulation runners and a substituted authored probe response;
the live transport's frozen scope refuses invocation. The report deliberately keeps
`provider_calls_observed: null` and `network_observation_performed: false`. Fabricated
transport counters, permissions and installed runtime metadata are not external-call
proof. The source record names the relevant files and the limits of this inference.

Unit adapter records can simulate product accounting (172 named observations and
104 target-file Worker observations) without running those products. Their `evidence_origin`
and adjacent provenance identify authored observations. The sole physical comparison
record is the fixed actual-session directory. `actual_target_workers_observed`
counts only the monitored target; peer Workers are not enumerated. Local validation executes zero actual
candidate input files. `observer/legacy/diagnostic-trace-audit.test.mjs` is never run.

After the root owner activates scope and writes the reviewed release, from this root:

```powershell
node observer/actual-cli.mjs preflight
```

Only a complete preflight may be followed once by:

```powershell
node observer/actual-cli.mjs run
```

A blocked actual result is the terminal observation for this session. Retain it and
all not-run cells; do not patch source/configuration and resume the same comparison.
