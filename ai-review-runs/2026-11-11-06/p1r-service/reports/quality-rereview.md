# P1-R code quality re-review

Date: 2026-11-11. Final quality verdict: **PASS within the reviewed offline, synthetic, single-process prototype scope. Q-01 is resolved. No quality-review findings remain open.**

This is the focused re-review requested after the Q-01 correction. The broader source/test review and its original result remain in `quality-review.md`. Neither that report nor `quality-review-probes.json` was overwritten. The parent task owns the final full-suite and CLI smoke runs; this report does not assume their results.

## Resolution and independent observations

`doc_service/dispatcher.py:27–33` now serializes the validated envelope and performs strict UTF-8 encoding before authentication, request registration, or business mutation. This checks nested object keys and values as well as `request_id`. Lone surrogates raise `EnvelopeError`, which the existing CLI boundary converts to the content-free malformed-input diagnostic and exit 2. Valid Unicode scalar values remain supported.

The independent `quality-review-reprobe.py` runner loaded the **identical original input bytes** from the preserved initial failure JSON and invoked the actual CLI, using a separate temporary state directory for each case.

| Independent subprocess case | Observed result |
|---|---|
| Exact original lone-surrogate request ID | Exit 2; empty stdout; only `ENVELOPE_ERROR: malformed JSON request`; no traceback |
| Valid request followed by that original input | The valid request produced exactly one successful response; malformed line exited 2 without traceback |
| Lone surrogate in an edit title, tag, or nested key | All three cases exited 2 after two successful setup requests. Reopening the actual persisted store showed the document still at version 1 with unchanged metadata, no edit history, and no request receipt for the rejected edit or following request |
| Korean and valid non-BMP characters represented by JSON surrogate pairs | Successful ingest/process/edit, exit 0; request ID, title, and tag preserved exactly in response and persisted document |
| The same valid characters represented directly as UTF-8 | Successful ingest/process/edit, exit 0; exact values preserved |

All **7/7 independent cases passed**. The runner verified the initial failure JSON and initial review report SHA-256 hashes were unchanged, and recorded hashes showing no production source changed during the recheck. No production code, tests, immutable bundle inputs, or earlier evidence was edited by this reviewer.

## Fresh executed checks

```powershell
& '.venv/Scripts/python.exe' -B -X utf8 run_tests.py --pattern test_regressions.py --output reports/quality-review-rereview-regressions-01
& '.venv/Scripts/python.exe' -B -X utf8 reports/quality-review-reprobe.py
```

The regression suite executed **30 tests: 30 passed, 0 failed, 0 skipped**, exit 0. The independent reproduction runner also exited 0 after asserting all seven cases and evidence/source preservation.

Fresh evidence is retained in `quality-review-rereview-regressions-01/result.json`, its `unittest.log`, and `quality-review-reprobe.py` / `quality-review-reprobe.json`.

The worker's preserved `worker-red-quality-unicode-01.txt` was also read: the new request-ID test and three nested-value/key subtests failed before the fix. The separate green regression/core logs were read as supporting evidence; the passing results above are this reviewer's own fresh executions.

## Unchanged material limit

Removed file bytes/modes are still retained **in memory**, with no durable journal coordinating filesystem changes and SQLite. Caught-exception rollback is verified, including the initial review's successful COMMIT-denial probe after two physical deletions. Forced process termination or power loss between those deletions and the SQLite commit is **not guaranteed or tested**. The quality pass covers the stated prototype scope and does not imply production readiness or crash atomicity across both stores.
