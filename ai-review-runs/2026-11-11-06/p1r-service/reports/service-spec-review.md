# P1-R service specification review

Review date: 2026-11-11. Initial verdict: **NOT SPEC COMPLIANT — four reproduced issues require correction.** This is an implementation review of `doc_service/**`, not a rerun of the parent task's entire acceptance harness or a claim about real users/live AI/security deployment.

Inputs reviewed: immutable sibling bundle `implementation-prompt.md`, `implementation-spec.json`, `cancellation-retention-policy.json`, `runtime-contract.json`, and the scenario execution map. Historical `not_executed` / preparation-stage wording was correctly treated as historical; current implementation authorization was not questioned.

Production and bundle files were not modified by this reviewer. Reproductions import the actual service and create fresh temporary stores. The junction and read-only attributes were removed before temporary-store cleanup. The source line numbers below identify the implementation as reviewed before fixes; retain this report and initial reproduction JSON as the failure evidence.

## Findings

### SR-01 — P1 — Preserve successful request identity after redacting its cached content

Locations: `doc_service/repository.py:183–186`; `doc_service/dispatcher.py:108–117`.

`scrub_cached_document` clears `requests.response` on delete/purge. The dispatcher subsequently treats that successful-but-redacted request like an unsuccessful request and calls `_operate` again. This violates the explicit idempotency rule “never reapply the mutation.” It is reproducible through ordinary authorized requests, with no direct state tampering:

1. Ingest/process D001; back up `b`; restore with request ID `restore-once` (live version 2).
2. Delete v2, undelete v3, then edit v4 to a new confirmed title (live version 5).
3. Replay the exact `restore-once` request. Actual: the old snapshot is restored again, the user's new title/confirmation is replaced, and version advances to 6. Expected: no second mutation; redact/reject/replay safely without changing the current document.

A second manifestation uses an allowed fixture registered under an alias: ingest with request ID `ingest-once`, tick 2,592,000 seconds to purge, then replay the same successful ingest. Actual: a fresh UUID is registered, original bytes are copied again, a new `created_at` is allocated, and monthly document usage is charged again. Expected: the old successful request cannot create a new document after purge. The canonical D001 path's lifecycle check masks this for canonical IDs, so the existing canonical-only expiry tests do not cover it.

Evidence: `spec-review-repro.py` and `spec-review-repro.json`, cases `restore_reapplied_after_undelete` and `purged_alias_ingest_replay`. Both reproduced on the actual dispatcher. Retain a content-free success marker independently of cached response content, so redaction cannot re-enable execution.

### SR-02 — P1 — File cleanup failure occurs after restore has irreversibly committed live DB changes

Locations: `doc_service/repository.py:87,100–104`; `doc_service/recovery.py:129–131,171`; `doc_service/lifecycle.py:130–141`.

The transaction commits SQLite before running file deletion callbacks. An actual Windows filesystem failure in those callbacks is returned to the caller as an operation failure even though restored documents, lifecycle changes, request success cache, and version increments are already committed. This violates `restore.failure_rule`'s guarantee that a failed restore leaves the post-maintenance live baseline unchanged; it can also leave purged original bytes behind.

Reproduction (one process, original fixed PDFs, temporary store only): ready D001; create a one-document backup; ready D002; mark only D002's retained blob read-only with `os.chmod(..., stat.S_IREAD)`; restore the earlier backup. Actual response is `INTERNAL_ERROR`, yet D001 advances 1→2 and D002 is removed from the DB with a `purged/recovery_removal` ledger. D002's blob still exists. Repeating the same restore request returns cached success. The pre-restore and post-failure business states differ.

Evidence: `spec-review-atomicity.py` / `spec-review-atomicity.json`. This uses a real Windows read-only file, not a mocked callback or concurrency scenario. Stage reversible file removals/promotions before DB commit or otherwise make failure semantics preserve the contract; do not turn a failed callback into an apparently rolled-back restore.

### SR-03 — P2 — Intermediate state junctions permit writes outside the configured state root

Locations: `doc_service/repository.py:143–147`; `doc_service/ingest.py:48–53`; `doc_service/recovery.py:46–49`.

`blob_path` and `snapshot_path` concatenate path components without resolving and checking the complete destination. In a fresh service, create an owner directory junction `state/blobs/P01` pointing to a separate test directory, and similarly `state/snapshots/P01`; issue normal ingest and backup requests. Both succeed and place original/snapshot bytes outside `state`. The existing `remove_path` guard does not protect writes and may later prevent cleanup of those escaped files.

Evidence: `spec-review-repro.json`, case `state_junction_escape`: `outside_blob_files` contains the original SHA-named PDF and `outside_snapshot_files` contains the manifest, DB, and snapshot blob. This requires an existing local junction in the state hierarchy; it is **not** a claim that an unprivileged synthetic API account can create host junctions. It nevertheless violates the explicit storage requirement that resolved paths remain under state roots, in the specified Windows environment. Validate existing intermediate components and resolved destinations at the write boundary.

### SR-04 — P2 — Malformed UTF-8 exits 1 with a traceback instead of the transport's exit 2

Location: `doc_service/__main__.py:23–29`.

The `UnicodeError` handler is inside the loop body, while `TextIOWrapper` decodes the next line in the iterator before entering that handler. Sending the two bytes `FF 0A` to the real CLI yields exit code 1 and a Python traceback. The runtime contract requires malformed JSON/envelope input to emit a content-free diagnostic and exit 2. Catch decoding at the read boundary (including iteration), and retain the actual subprocess regression.

Evidence: `spec-review-repro.json`, case `invalid_utf8`, including actual return code and stderr. stdout is empty.

## Review coverage and limits

All production modules were read. The following paths were traced against the JSON contracts: exact operation argument keys and non-boolean numeric validation; synthetic-token authorization and owner scoping before target-specific maintenance; immutable allowlisted ingest and canonical fixture ID mapping; recorded provider key lookup without fallback; NFKC/token-frequency search; versioned edit and exact confirmation-set undo; half-open deletion/document/snapshot expiry; current lifecycle/clock/revocation overlays and restore version floors; current-read quota accounting; and the shared S12 completion handler's active/auth → stale → duplicate → matching-processing guard order. These checks did not produce another concrete finding in the specified single-process scope.

The parent task supplied existing acceptance 35/35, CLI 8/8, core 17/17 and regression 17/17 results. Those successful reports do not override the independent reproduced failures above. This initial review did not repeat the whole acceptance harness; parent-owned harness/report correctness is a separate review scope.

Independent executed commands (service directory, Python 3.12.10 venv):

```powershell
& '.venv/Scripts/python.exe' -X utf8 'reports/spec-review-repro.py'
& '.venv/Scripts/python.exe' -X utf8 'reports/spec-review-atomicity.py'
```

Both reproduction scripts exited 0 after recording the observed defective behavior. Script exit 0 here means the reproduction ran successfully; it does **not** mean the service passed the contract. Re-review the four cases and relevant regressions after corrections before marking this specification review passed or proceeding to the quality review.
