# P1-R service specification re-review

Date: 2026-11-11. Verdict: **SPEC COMPLIANT within the reviewed offline, fixed-input, single-process service contract.** All four findings from `service-spec-review.md` are resolved and independently rechecked. No remaining concrete service specification issue was found. The service can proceed to the separate quality review.

This is a focused re-review of SR-01 through SR-04 and their changed execution paths. The initial broad source/contract review remains in `service-spec-review.md`; initial failure reports remain unchanged. The parent task owns final whole-harness acceptance, measurements, README/delivery reporting, and their final claims.

## Verified resolutions

| Finding | Current implementation | Independent observed result |
|---|---|---|
| SR-01, successful requests re-executed after cache redaction | `repository.py:61–76` stores success independently; `dispatcher.py:84–90,116–135` separates content-free receipts from full responses and prevents already-successful requests from executing again. | Exact original alias-ingest replay after purge returns `NOT_FOUND` with zero documents; exact restore replay after delete/undelete preserves version 5 and the new confirmed title. No mutation is re-applied. |
| SR-02, restore failure after DB commit | `repository.py:90–129` runs removal callbacks before COMMIT and rolls back on exceptions; `repository.py:192–216` retains file bytes/modes in memory for rollback. `dispatcher.py:139–142` returns `RESTORE_INTERRUPTED` for unexpected restore exceptions. | Original real Windows read-only failure now leaves the entire inspected baseline unchanged. A stronger two-removal case proves the first blob was physically deleted before the later read-only blob failed, then verifies both bytes/modes and database state were restored. The failed request remains unsuccessful and retryable; after repairing the file attribute, the identical request succeeds and removes both live-only blobs. |
| SR-03, state-root escape through junctions | `repository.py:168–190` resolves destinations and rejects intermediate junctions/symlinks; blob, snapshot and temp paths use this guard, including the ingest/backup promotion path. | Original owner-directory junction setup causes the API operations to fail safely; no blob or snapshot file is written outside the configured root. |
| SR-04, invalid UTF-8 handling | `__main__.py:23–29` reads binary lines and performs UTF-8 decoding inside the transport error handler. | Original `FF 0A` input exits 2, stdout is empty, stderr has the content-free envelope diagnostic and no traceback. The regression also confirms a valid preceding line is processed once. |

The replay fix continues to authenticate, authorize current scope, apply due expiry, and check current visibility before returning a response or receipt. A receipt contains IDs, versions, timestamps and operation outcomes, not title/category/tags/extracted text/original bytes. Failed requests remain retryable; redaction does not erase their distinction from successful mutations.

## Fresh verification evidence

All commands below ran from the service directory using its Python 3.12.10 virtual environment. Every listed command exited 0.

```powershell
& '.venv/Scripts/python.exe' -X utf8 'reports/spec-review-rerecheck.py'
& '.venv/Scripts/python.exe' -X utf8 'run_tests.py' --pattern 'test_regressions.py' --output 'reports/spec-review-rereview-regressions-01'
& '.venv/Scripts/python.exe' -X utf8 'run_tests.py' --pattern 'test_core.py' --output 'reports/spec-review-rereview-core-01'
& '.venv/Scripts/python.exe' -X utf8 'run_tests.py' --pattern 'test_cli.py' --output 'reports/spec-review-rereview-cli-01'
```

| Suite | Executed | Passed | Failed | Skipped | Evidence |
|---|---:|---:|---:|---:|---|
| Regression | 27 | 27 | 0 | 0 | `spec-review-rereview-regressions-01/result.json` |
| Core | 17 | 17 | 0 | 0 | `spec-review-rereview-core-01/result.json` |
| Real CLI | 8 | 8 | 0 | 0 | `spec-review-rereview-cli-01/result.json` |

Total fresh suite results: **52/52 passed**. The separate independent reproduction runner's assertions also all passed. Its evidence files are:

- `spec-review-repro-after-fixes.json`: unchanged original input sequences for replay, UTF-8, and junction failures.
- `spec-review-atomicity-after-fixes.json`: original read-only failure, now returning `RESTORE_INTERRUPTED` without changing the baseline, including repeated attempts while the file remains read-only.
- `spec-review-rerecheck-result.json`: stronger multi-file rollback, recorded actual removal sequence, bytes/modes preservation, unsuccessful request record, successful retry after repair, and SHA-256 of the reviewed production files.

The independent runner checks and records that the initial `spec-review-repro.json` and `spec-review-atomicity.json` hashes are unchanged. No production or bundle source file was edited by this reviewer; only new review scripts/results/reports were created. All test state was temporary and cleaned up.

## Exact assurance scope

The file/DB test verifies **caught-exception rollback within the specified single process**, including a real Windows read-only deletion failure after an earlier deletion succeeded. It does not establish atomicity across arbitrary power loss, forced process termination during the commit window, concurrent processes, or hostile concurrent filesystem replacement. Those stronger guarantees were not claimed by this review and are outside its stated synthetic runtime scope. Existing current-clock, revocation, lifecycle overlays, stale/duplicate job completion, and authority checks remain covered by the reviewed code plus the freshly passing core/regression suites.

All SR-01–SR-04 statuses: **resolved**. Open findings from this service specification review: **none**.
