# Local concurrency observation tools

This version is preparation and local synthetic validation only. It does not execute any file under `inputs/`, call providers, or perform genuine environment/transport probes. The frozen actual C01–C04 cells remain `not_run`.

From the implementation root, using the pinned Node executable:

```powershell
node observer/cli.mjs check
node observer/cli.mjs prepare
node observer/cli.mjs local-selftest
node --test --test-reporter=tap --test-concurrency=1 observer/audits.test.mjs observer/protection-sequence.test.mjs observer/review-regressions.test.mjs
node --test-reporter=tap observer/harness.checks.mjs
```

`check` is the default and is read-only. `prepare` creates a new append-only record root with all four actual cells `not_run`, explicit disabled invocation descriptors, pins, and required log paths. `local-selftest` creates fixed authored fixtures under a unique `records/local-synthetic-*` root and runs real Node parents/file children/Workers against those fixtures. It uses the original 26+5+7+5 names as inert test labels; these are not product test results. `harness.checks.mjs` must be invoked standalone: inherited `NODE_TEST_CONTEXT` is refused, never cleared to bypass Node's guard. `run`, `compare`, `actual`, extra paths, and caller-provided synthetic approval flags are rejected.

The shared `--require parent-preload.cjs` bridge observes direct file children through `ChildProcess.prototype.spawn`; it preserves the original return, throw, and emitted events and observes errors with `errorMonitor`. Node's `--import` alone did not initialize this installed Node test parent; that failed attempt is retained. Exact entry paths, parent/child PIDs and a unique cell nonce identify roles. The target-only identity sidecar binds detailed trace files to the observed target child. Peers never import the detailed tracer. Worker termination exit 1 is audited separately from file/runner failure.

`prepared-invocations.mjs` and `observer-config.mjs` also contain the unexecuted actual configuration route. It validates pinned descriptors and the on-disk scope before `target-preload.mjs` can load exactly `inputs/00-target/diagnostic-trace.mjs`. The current scope is false, and CLI actual dispatch is disabled. A separately authorized activation must bind the observer PID and enable dispatch/scope; no actual-path operational claim follows from the synthetic tests.

`tap-audit`, `lifecycle-audit`, `target-trace`, `exposure`, and `cell-audit` separate observed execution outcomes from evidence completeness and exposure. Both exact focus windows span `test.body.start` through `after-hook.end`. A requires zero peer lifetime overlaps; B requires at least two peers fully spanning each window. A local IPC clock bracket check precedes comparisons. Lifetime overlap is not proof of CPU/disk contention. Any failed, incomplete, insufficient, open, reused, or skipped-prior cell prevents a later start. There are no retries, replacement cells, or forced process kills.

The synthetic B fixtures use filesystem barriers to guarantee a controlled overlap. Their 15-second barrier guard exists only in authored synthetic fixtures, not in candidate/product code or actual comparison deadlines. Normal synthetic runs create 26 real synthetic Workers per cell (104 total); the `target_exit7` negative fixture creates none. Intentional negative outcomes remain failures with later cells `not_run`.

`protection.mjs` inventories immutable inputs (including preexisting record files), the frozen plan, dependency pins, Node runtime, observer code, scope and protected state. New input record files are inventoried; prior bytes cannot change. Symlinks, traversal, unknown top-level input directories, and unlisted non-record sources are rejected. All writes use new record roots and exclusive file creation. Legacy observers and strict trace audit files are unchanged.

Both prepared and synthetic invocations enable `--report-on-fatalerror`, a unique per-cell `--report-directory`, and `--report-exclude-env`. The native report inventory retains file paths, byte counts and SHA-256 hashes without dumping report contents or environment values. A readable, enabled, empty directory is labeled only `no_report_observed`. Missing/unreadable/malformed collection is unavailable; any observed report blocks as unexplained. No native fatal crash has been induced or verified.

The shared protection tracker compares post-cell observations against that cell's captured precheck and carries each latest complete inventory forward. Records added by C01 therefore become immutable for C02 and the final check. Every precheck result and fixture inventory is retained. A rejection preserves its exact failed observation, stop reasons and attempted cell ID even if a later observation looks normal. It keeps execution `not_run` but consumes that cell ID; automatic reuse is forbidden.

Clock collection registers terminal listeners before requests, settles missing replies on exit/close/error, and always persists unavailable evidence with observed raw terminals. The authored helper's live IPC is gracefully disconnected on failure; no deadline or kill is added. Capture descriptors/listeners are released after collection, and missing terminals are never fabricated. Authored EventEmitter cases cover premature terminals, send errors and cleanup; normal calibration still uses the fixed genuine local Node child.

Development RED records, unexpected failures, source snapshots and later validations are retained separately under `records/`. Never run the immutable legacy test file directly: its historical fixture policy writes/deletes beside itself. Current tests exercise its unchanged `auditTrace` through new record-local fixtures instead.
