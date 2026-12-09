# Latency v01 — local implementation and review map

This release implements the approved worker separation for local validation.
It does **not** authorize or execute a real model call, installed Codex process,
authentication read, network request, or genuine environment probe. Every new
operational transport/probe entry is disabled by `transport-latency-v01/scope.mjs`.
The synthetic fixtures are never user consent or genuine environment evidence.

## Production graph

`controller-latency-v01/runner.mjs` → async `conditions.mjs` bootstrap →
`monitor.mjs` → fixed `worker-host.mjs` / `worker.mjs` → `heavy-check.mjs` →
the **unchanged** `controller-v06/conditions.mjs` validators.

The main bootstrap reads only the small plan identity and explicit control.
The worker constructs the original fixed plan, then runs the original checks.
Like the original monitor, the worker retains that immutable plan object;
**no successful check result is cached**. Every job rereads current candidate,
plan, request, local proof, permission dependencies, and environment evidence.

- Fast main-thread polling rereads strict control and request bytes plus the
  direct permission descriptor. Its 25 ms cadence is an observation interval.
- `periodic` is restricted to the reserved `inflight` checkpoint and executes
  the original `checkCurrent(full:false)` workload. This retains every original
  background guard without repeatedly hashing the installed executable.
- `required` jobs cannot use `inflight`; each required gate requests a fresh
  `checkCurrent(full:true)`. Bootstrap, actual dispatch, raw adoption, slot and
  batch publication/completion are awaited.
- Every reply must match generation, checkpoint, inspection kind, complete
  immutable tuple, and tuple hash. The receiver also rereads current fast state.
- One heavy job can be in flight. A required gate may wait for that job and
  then requests its own fresh check. Concurrent required gates fail closed;
  they do not create an unbounded queue. Periodic work is scheduled after the
  preceding job completes.
- Halt, worker failure, message deserialization failure, unexpected exit, and
  unavailable verification are latched. A known `failed` state is never lowered
  by later unavailability. Stop/dispose detaches waits and consumes late results.
- A stuck job has no added product timeout. Local tests have explicit harness
  timeouts; the optional L01 45 s guard applies only to its synthetic read.

`provider.mjs` awaits every prior gate, preserves late raw bytes/accounting, and
passes `beforeDispatch` and `finalCheck` through `transport-latency-v01/n05.mjs`
and `runtime.mjs` to `appserver.mjs`. The awaited hook runs after runtime read,
hash/version, isolation, App Server initialization and thread preparation.
`turn/start` stdin write then performs the final synchronous current/signal
check. An absent, false, failed, or interrupted async gate never dispatches.

The existing v05 semantic validators, three explicit batches of six, every
predecessor reread, no retry/replay of partial or failed batches, accounting,
R3-B open/nonblocking state and approval scope are reused. This does not connect
the separate semantic v06 behavior to live transport. `C`, `new_other`, `U01`,
`U02` and whole user-final conclusions remain `not_run`.

### SPEC-01 durable finalization correction

The independent v01 review reproduced a cleanup failure whose returned result
was on hold while its saved legacy completion still passed a predecessor read.
The original reproduction files and the pre-correction runner/README bytes are
preserved. The correction changes only the new latency path.

`evidence.mjs` invokes all original raw/slot/semantic evidence checks, then
requires `finalization.mjs` receipts. Before any passing report is written, each
invocation reserves its own create-only
`batches/<batch>/latency-finalizations/<uuid>/started.json`. A normal cached
recheck also reserves a new transaction; an older receipt cannot complete it.
An empty reservation or a missing/invalid receipt blocks continuation.

The runner releases its lock before creating a new legacy batch completion.
It then awaits the post-completion required gate and verifies that the
completion still matches the exact descriptor computed before writing it (or
the descriptor independently verified when reading a cache). Only after all
gates and cleanup succeed does it write the final transaction receipt. The
receipt is the last required publication operation; remaining worker disposal
cannot authorize or resume work.

The new reader verifies every transaction's binding, start descriptor, exact
completion path/hash, result path/hash, independently recomputed rows/counts,
and successful cleanup declaration. It also checks that every saved passing
proposal has its own receipt, so a surviving proposal with missing transaction
files cannot be covered by an older receipt. One initial completed transaction
is required. Raw-only recomputation before publication is explicitly labeled
and does not satisfy a final predecessor gate.

Failure markers remain best-effort diagnostics. A receipt is required even
when `batch-halted.json` and failure reports could not be stored. Removing or
preserving a failed lock alone never makes an uncommitted transaction complete.
During the unlocked interval before receipt creation, readers see an incomplete
transaction. `failed` evidence retains priority over missing/unavailable
evidence. Normal finalized rechecks and explicit EP02/EP03 continuation remain
supported without model replay.

### SPEC-02/03 write acknowledgement and failure priority correction

A local fault can leave every intended receipt byte on disk and still return
an I/O error. The v02 review reproduced that case with diagnostic writes also
failing: the current call returned on hold, while an independent reader accepted
the complete receipt. A write exception now causes exactly **one** read-back
of that same receipt path. It compares the original intended bytes, byte length,
and SHA-256. It does not retry the write, a checker, a model, or a batch.

- An exact match confirms the commit. The returned result remains
  `finished/passed`, consistent with the exact saved report and receipt.
- Partial or different bytes, a missing file, or an unavailable read cannot
  confirm the current call. It remains `on_hold/unavailable` unless an earlier
  known failure requires `failed`. The I/O error alone is not semantic failure.
- The returned `finalization_commit_observation` retains the original write
  error and the single read result. `finalization_commit_observation_artifact`
  separately reports best-effort observation storage; its persistence error is
  explicit when the observation could not be saved. Diagnostic write failure
  cannot reverse an already exactly confirmed commit or provide commit authority.

Independent receipt reads also reconstruct the required `jsonBytes` format
from verified binding and exact descriptors, using the same receipt field order
as the writer. They compare those bytes rather than reserializing the observed
object. Whitespace, reordered outer/binding/descriptor keys and alternate string
escapes cannot turn an observed byte mismatch into a later accepted receipt.
The reader still runs every original raw/slot/semantic check.

There is a specific evidence limit: if the receipt bytes are complete but the
recovery read and every diagnostic write fail, the current call remains
unconfirmed. A later independent read may establish that the exact commit bytes
exist, but it cannot retroactively prove the earlier call confirmed them or
recover an error observation that no storage channel accepted. The returned
in-memory observation and actually persisted observations are different evidence.
No additional storage system or endless chain of final markers is introduced.

The new runner passes known `failed` evidence from finalization, error and row
states through both same-batch and predecessor admission. It preserves that
failure if the predecessor diagnostic itself or later failure reporting cannot
be written. Both paths refuse dispatch. The independent partial-receipt case
already blocked continuation before this correction; the new tests preserve
that fail-closed distinction without relabeling every I/O error as `failed`.

Only the new latency `finalization.mjs`, `runner.mjs` and this README changed
for these corrections. Their previous bytes are preserved under
`records/latency-v01/source-code/spec02-before/`. The v01/v02 failed reviews,
reproductions and RED runs remain untouched. The create-only v03 handoff records
the final hashes and targeted validation; full-suite and fixed L01 execution
remain the parent's separate review/finalization steps.

### QUALITY-01 settled transport evidence during verification drain

The independent quality review reproduced a fulfilled response, and separately
a `TransportError.response`, being replaced by an exception from `track`'s
pending Worker drain. The transport had already preserved 28,899 raw bytes and
one synthetic dispatch, but the provider lost the response reference and reported
unknown accounting. The original quality reproductions and pre-change bytes
remain preserved under `records/latency-v01/source-code/quality01-before/`.

`track` now captures operation fulfillment or rejection before awaiting the
same existing periodic verification. A failed check or cancellation still
rejects tracking and remains latched. Its separate `TrackVerificationError`
preserves the response and original error object (`operation_error`), plus the
verification error (`verification_error`). It does not mutate the original
response/error or the monitor's shared failure. Either known failed outcome
takes priority over unavailability. No operation, check or model is retried.

The new provider keeps the existing `error.response` evidence contract: it
preserves raw bytes, independently rereads the exact transport record for
observed accounting, and then refuses adoption. Usage, transport settlement and
verification failure are separate returned and private failure-record fields.
A fulfilled transport is not proof that verification passed. Observed one and
zero remain distinct from unknown/null; cancellation does not erase any of them.
The original controller/evidence validators and N05 transport remain unchanged.

L01 measurement boundaries are unchanged: `read_elapsed_ms` covers the async
file read, `track_elapsed_ms` covers the tracked operation through its pending
Worker drain or detached failure, and `track_drain_ms = track_end_ms - io_end_ms`.
Normal tracking still waits for that periodic result; the fix does not shorten
drain by skipping it. Bootstrap, prime and worker disposal remain separately
recorded. The fixed harness/plan were not changed or executed for this correction.

`m07-latency-track.test.mjs` covers fulfilled and rejected outcomes, normal drain,
Worker protocol failure and cancellation with 0/1/unknown accounting. Its
test-owned `support/latency-track-worker.mjs` runs the real pure checker before
holding a periodic reply or making its generation stale. This is explicit
scheduling/protocol fault injection, not a mocked passing validator. Integrated
cases use real provider/N05 storage and authored local transport responses.
The existing seven isolated-byte tests previously awaited implicit fulfillment
when their fake invoke resolved on abort. They now require the verification
wrapper, the exact settled fixture response, each original failed/unavailable
classification, the abort signal, and refusal both after mutation and after
restore. Their earlier failed run and previous test bytes are preserved; no
integrity guard was relaxed to accommodate the new return contract.

### Local test reliability after the first full regression

The parent ran 89 test files / 1,472 cases at candidate `ababcbc...`: 1,464
passed, 3 failed and 5 were cancelled. The full raw record and the exact test
process non-exit observation are preserved. No L01 experiment was started.
Two small native `node:test` reproductions confirmed that a timeout does not
stop an old async body: its later `finally` can remove the next test's global
fs mock, or its writes can be counted by that next mock. The late-Worker test
also assumed a response within a fixed 700 ms and omitted cleanup on assertion
failure. These are local test lifecycle defects; no product guard was changed.

Only the five affected test files use `m07-latency-test-lifecycle.mjs`. Their
existing 20/45/60-second (and other existing) test limits were not increased.
The helper propagates test cancellation to fixture execution, owns resource
cleanup, and waits for the old body to quiesce before another body starts.
Fault handlers are restricted to one explicit fixture directory and removed
by their own registration; an old restore cannot remove another owner's fault.
A timed-out body cannot install a new fault; a late owned Worker is terminated.
Failure to quiesce poisons this test file so another body is refused.

The helper's 5-second cleanup guard and 10-second default observation guard
are **test-only** diagnostics, not product execution deadlines. Separate
SharedArrayBuffer observations/barriers report a real worker check's arrival,
completion and reply. The late-reply test waits for the actual audit generation
instead of assuming 700 ms, and every relevant assertion path disposes resources.
The real checker and receiver validation remain unchanged.

The original `candidate/scripts/run-tests.mjs` is byte-identical. A new explicit
local regression command preserves its preparation check, exact-file selection,
raw output, before/after candidate hashes and create-only records, while fixing
file concurrency at 4 and requiring all tests passed with zero failed,
cancelled, skipped and todo before producing a full-suite local proof:

```powershell
node candidate/scripts/run-tests-latency-v01.mjs latency-v01-full-v02
```

That full command is for the parent's next independently reviewed run. The
implementer executes only the affected files and narrow helper regressions.
Earlier failed runs remain failed records; the new profile does not reinterpret
them. The fixed L01 plan and harness remain unchanged and unexecuted.

## Original bytes and derived files

Only copied `candidate/v06/contracts.mjs` was edited in an existing path. Its
original bytes are archived at
`records/latency-v01/source-code/candidate/v06/contracts.mjs`. The new v06 audit
reader maps exactly six complete original descriptors to identical local audit
bytes. No basename fallback, parent fallback, extra descriptor field, changed
hash, or changed byte length is accepted. Missing local bytes remain unavailable.
The original private expected/audit/catalog/pins and 204 decisions are unchanged.

New derived modules, with behavioral changes confined to these new paths:

| New module | Source | Behavioral changes |
| --- | --- | --- |
| controller-latency-v01/runner.mjs | controller-v06/runner.mjs | Async bootstrap/gates/disposal; worker ownership before lock; failed publication/cleanup withdraws prior passing artifact; failed status precedence |
| controller-latency-v01/provider.mjs | controller-v05/provider.mjs | Await gates; carry actual-dispatch and final-check hooks |
| transport-latency-v01/n05.mjs | transport/n05.mjs | Local-only live guard; propagate hooks; preserve measured timing on success/failure |
| transport-latency-v01/appserver.mjs | transport/appserver.mjs | Local-only guard; async final dispatch barrier and last fast check; allowlisted stage timing |
| transport-latency-v01/runtime.mjs | transport/runtime.mjs orchestration | Local-only guard; hooks/timing forwarding and failure timing |
| transport-latency-v01/runtime-operations.mjs | transport/runtime.mjs helpers | Per-stage read/hash/version timing; same isolation logic retained |

Relative import path rebasing is version-only. The new job, worker, monitor,
bootstrap, scope, timing and relocation modules implement the new behavior.
All original runtime/controller files remain byte-identical.
The SPEC-01 additions are `controller-latency-v01/finalization.mjs` and
`controller-latency-v01/evidence.mjs`; the latter delegates to the unchanged
legacy evidence module and adds the receipt requirement.

## Timing evidence

`timing.mjs` accepts only runtime_read, runtime_hash, runtime_version,
isolation_prepare, appserver_data_prepare, initialization, thread_prepare,
actual_dispatch and raw_persistence. Milliseconds use `performance.now()` and
`elapsed_ms = end_ms - start_ms`; UTC/timeOrigin are correlation only. Unstarted
stages have null values and `not_run`. Failed or cancelled work keeps its timing.
Timing metadata accepts no arbitrary text, credentials, tokens, or input content.
N05 preserves the runtime timing in its immutable transport record and response.

## Local tests and explicit synthetic boundaries

| Requirement | Test file(s) | Evidence |
| --- | --- | --- |
| Copy relocation | m07-latency-relocation.test.mjs | Six exact refs, 204 decisions, unknown/wrong/extra refs, actual isolated missing/changed local audit bytes |
| L01 | m07-latency-l01-contract.test.mjs | Fixed order/pairs/4 MiB/40 ms/threshold contract; no comparison execution |
| L02 | m07-latency-monitor.test.mjs | Six control modes plus permission during slow/stuck real workers; response_ms records; restored files do not resume |
| L03 | m07-latency-integrity.test.mjs; m07-latency-check-kinds.test.mjs | Real isolated code/plan/request/permission/proof/environment byte changes; missing environment; status precedence; periodic/full distinction |
| L04 | monitor, transport, runtime, integration | Late actual worker success rejected; mixed binding/generation/kind validation; observed dispatch and late raw retained |
| L05 | monitor, storage | One in flight/bounded required work; throw/exit/messageerror/dispose; real worker cleanup after lock/storage failures |
| L06 | transport, runtime | Full synthetic N05→runtime→AppServer child path; real local file read/hash; authored version/isolation boundaries; partial failures; raw storage failure; finite timing and redaction |
| L07 | integration, storage | Explicit 3×6, every predecessor reread, invalid/unknown/replay blocks; late adoption stop; storage and cleanup accounting/artifact consistency |
| SPEC-01 / L07 | m07-latency-finalization.test.mjs; m07-latency-finalization-boundaries.test.mjs | Cleanup/receipt EIO with failure-marker EIO; next batch blocked after lock removal; failed cache cannot use old receipt; unlocked interval blocked; current-call completion mutation; exact receipt bindings and missing/failed precedence; orphan proposed report |
| SPEC-02/03 / L07 | m07-latency-finalization-write.test.mjs; m07-latency-failure-priority.test.mjs | Single exact read-back after write EIO; partial/missing/mismatch/read unavailable; separate optional diagnostics; consistent confirmed return/cache/EP02; canonical receipt bytes; known failure at both admissions and diagnostic storage failures |
| QUALITY-01 / L04-L07 | m07-latency-track.test.mjs | Fulfilled and TransportError responses survive pending verification failure; raw/record/usage and 0/1/unknown accounting retained; cancellation and known failed precedence; normal periodic drain remains awaited |
| Local test reliability | m07-latency-test-lifecycle.test.mjs; affected check-kinds/failure-priority/finalization-write/finalization/monitor tests | Fixture-only fault ownership; timeout/body quiescence; late-resource cleanup; observed worker barriers; explicit file concurrency 4 and complete-pass record checks |

`m07-latency-isolated-fixtures.mjs` copies the entire candidate and immutable
plan/reference files beneath `records/latency-v01/isolated/case-*`. It substitutes
only operational provenance, the external probe response, and the installed
executable boundary with an explicitly authored local file. The **real worker**
imports this copied graph and uses its own fs implementation. All other old
validators run unchanged. Mutated original/after hashes, missing-file retention,
status, and restore-for-latch-only purpose are recorded. No parent-thread fs mock
is claimed as worker-side evidence.

`m07-latency-runtime-fixtures.mjs` substitutes only the external version response,
credential/isolation context, operational scope exclusion and host skills
inventory in a test-owned graph. It still performs real file read/hash and
spawns only `process.execPath` with `test/support/latency-appserver.mjs`.
The local child contains no network/auth/host-discovery code. Tests change real
control bytes during preparation and after observed dispatch, through the full
N05→runtime→AppServer stack. The version/isolation observations are synthetic;
their measured phases do not establish actual runtime latency improvement.

`support/latency-worker.mjs` runs the actual pure checker before delayed or
malformed responses. The messageerror test emits a labeled synthetic lifecycle
event on a real Worker. Storage tests inject main-thread write/unlink errors;
they separately observe actual Worker termination and preserve all call counts.

## L01 handoff: deliberately not executed during implementation

From this copied bundle root, after independent review and the final full suite:

```powershell
node records/latency-v01/l01-harness.mjs --run-fixed-once
```

The harness creates `records/latency-v01/l01-fixed-run` exclusively and refuses
reruns even after failure. It fixes a 4 MiB 0x5A file, 40 ms prime and order
no→old→new→new→old→no. Pair new #3 with baseline #1 and new #4 with baseline #6.
Each new read must be ≤ max(500 ms, 20×paired baseline), with every recorded
main synchronous monitor section ≤50 ms. These are local test acceptance
criteria, not product deadlines or general performance promises.

Before comparison it checks the exact historical checker source/candidate hashes
and ordered per-read path/bytes/hash fingerprint in main and worker. Both use
the same original `checkCurrent(full:false)`, purely inspecting the historical
failed run. The read-only benchmark worker adapter is not operational authority.
No guard is skipped to improve the comparison. The benchmark bootstrap is a
same-workload inspection, not evidence of a product `full:true` gate.

Each raw row preserves CPU, async filesystem request/callback gaps, read and
track duration, every main synchronous monitor section, heavy/worker counts,
generation records and workload fingerprint. Bootstrap, shared context setup,
prime, drain and disposal remain separate. Historical candidate bytes are
rechecked afterward. A failed match invalidates the comparison. No test imports
or executes the fixed final experiment.

Remaining limits: actual Codex/auth/network/model behavior and full real
preparation latency are untested; v06 live semantic connection is a later step.
Existing synchronous semantic assessment, predecessor evidence interpretation,
and storage work are outside the monitor-only L01 measurement. Changes restored
between every observation are not guaranteed detectable. No past failed result
or historical actual planned18/executed2/valid1/failed1/not_run16 was rewritten.
