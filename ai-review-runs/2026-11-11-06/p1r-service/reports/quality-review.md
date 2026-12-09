# P1-R code quality review

Date: 2026-11-11. Initial verdict: **CHANGES REQUESTED — one reproduced P2 transport defect.** All existing tests pass, but the new reproduction below is outside their current assertions. No additional actionable correctness or maintainability issue was found in the reviewed offline, fixed synthetic-input, single-process prototype scope.

This read-only review followed the passed specification re-review. It read all 13 production modules, all five test files, `acceptance.py`, `run_tests.py`, and `run_smoke.py`, with emphasis on exception handling, SQLite/file rollback, idempotency receipts, and assertions that might falsely pass. Production code, tests, immutable bundle inputs, and prior reports were not edited. New evidence uses only fresh temporary state and `reports/quality-review*` outputs.

## Q-01 — P2 — Keep escaped invalid Unicode from crashing response serialization

Location: `doc_service/__main__.py:31`, with the validating boundary at `dispatcher.py:23–27`.

The CLI decodes bytes as UTF-8 and accepts a nonempty JSON string as `request_id`, but JSON escape decoding can create a lone surrogate that cannot be written to strict UTF-8 stdout. Its error response retains that request ID, and `json.dumps(..., ensure_ascii=False)` followed by `print` occurs outside the existing transport exception handler. A single input line therefore terminates the real CLI with exit **1**, a Python traceback, and no JSON response. This is neither a handled business failure (exit 0) nor the content-free malformed-input failure (exit 2) required by the supplied runtime contract.

Reproduction input, encoded as ordinary ASCII/UTF-8 bytes (the `\ud800` text below is a JSON escape, not an invalid byte sequence):

```json
{"request_id":"\ud800","token":"synthetic-P01-token","op":"list","args":{}}
```

Observed stderr ends with `UnicodeEncodeError: 'utf-8' codec can't encode character '\ud800' in position 16: surrogates not allowed`, raised by line 31. The only state used is a new temporary service root. This does not depend on a damaged database, a concurrent process, altered fixtures, or live AI.

Use an explicit consistent boundary: reject non-scalar Unicode as malformed input before dispatch, or make response JSON serialization escape characters that strict UTF-8 cannot encode. Verify the real subprocess returns a documented exit/result with no traceback, including a valid request preceding the invalid one. Preserve the initial failure evidence in `quality-review-probes.json` and record the correction separately.

## Fresh verification

Commands executed from the service folder using the local Python 3.12.10 virtual environment:

```powershell
& '.venv/Scripts/python.exe' -B -X utf8 run_tests.py --output reports/quality-review-suite-01
& '.venv/Scripts/python.exe' -B -X utf8 reports/quality-review-probes.py
```

| Check | Observed result |
|---|---|
| Full unittest discovery | 58 executed, 58 passed, 0 failed, 0 skipped; exit 0 |
| Included full C v4 acceptance | 35 groups passed, 0 failed; 716 actual request records |
| Additional database-commit failure probe | Passed: both live-only blobs were physically removed before SQLite denied COMMIT; response was `RESTORE_INTERRUPTED`; full inspected baseline and both files were restored; transaction depth, active transaction, and callback queue were cleared; the identical request then succeeded |
| Escaped lone-surrogate CLI input | Failed protocol boundary: exit 1, empty stdout, traceback |
| Production file preservation during probes | All 13 SHA-256 hashes unchanged; hashes recorded in probe JSON |

Evidence: `quality-review-suite-01/result.json`, `quality-review-suite-01/unittest.log`, `quality-review-suite-01/acceptance/summary.json`, `quality-review-suite-01/acceptance/requests.jsonl`, and `quality-review-probes.py` / `quality-review-probes.json`. The full suite's printed timeout report is the deliberate `test_smoke_timeout_preserves_partial_output_and_no_invented_exit` negative test, not an actual smoke failure. The probes' script exits 0 after recording observations; that exit alone does not mean every probe passed.

The acceptance runner's current predicates require zero hidden setup/transport failures, actual retained PDF bytes, exact recorded provider responses/keys, current get/index results after updates, physical expiry cleanup, real production completion outcomes, and known expected fields. This review found no further concrete false-pass defect in those current paths. Passing these checks is evidence for their stated synthetic cases, not exhaustive input or security coverage.

## Material assurance limit

`Repository.transaction` keeps removed bytes and modes **in memory** until SQLite commit (`repository.py:98–125,192–216`). The independent commit-denial test and existing read-only-file test establish rollback for caught exceptions while the single process survives. There is no durable filesystem/SQLite journal coordinating both stores. Forced process termination or power loss after a precommit file deletion but before SQLite commits can therefore leave the database referencing a missing original; this recovery behavior is **not guaranteed or tested**. That stronger guarantee is outside the supplied vectors and does not become a new prototype blocker here, but the result must not be described as production-ready or crash-atomic across filesystem and database.

Other intentionally unclaimed guarantees include concurrent processes, hostile concurrent path replacement, live model behavior, real users, and deployment security. Remaining actionable quality findings: **Q-01 only**. Re-review its correction before declaring the quality review passed.
