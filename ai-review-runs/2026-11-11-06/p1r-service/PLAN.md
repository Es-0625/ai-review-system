# P1-R implementation plan

> Execute the approved C v4 prompt with subagent-driven-development, test-driven-development and verification-before-completion. Current user authorization covers implementation and tests. No additional design approval is needed.

**Goal:** Implement and measure the offline synthetic-account JSON-lines service defined in the immutable sibling `bundle`.

**Architecture:** A single-process dispatcher uses SQLite transactions, private immutable original blobs, recorded metadata and a common job completion handler. Recovery stages account snapshots before committing; authoritative clock, revocations and lifecycle records remain outside restorable state. Tests send real requests and inspect actual storage.

**Tech stack:** Windows x64 CPython 3.12.10, offline pinned PyMuPDF 1.28.2, sqlite3 and unittest. This workspace is not a Git repository; the explicitly requested separate folder and a SHA-256 ledger provide isolation/preservation.

## Tasks

- [x] Preserve all existing run files and the main MD; create an offline virtual environment and validate the input bundle.
- [x] Write failing service tests, then implement envelope/auth/storage, PDF ingestion, explicit processing, recorded provider and search. Public API: `Service(assets, state_dir, clock=...)`, `dispatch(request)`, `close()`; CLI delegates to this API.
- [x] Extend tests and implementation for edits, single undo, deletion, expiry, quotas, token revocation and staged snapshots. Use exact policy deadlines and version rules.
- [x] Connect S12 capture/redelivery to `doc_service.jobs.complete_job` and implement real-boundary failure hooks visible only to tests.
- [x] Independently run all concrete access/policy requests, S01–S16, 120 supported/12 unsupported PDFs, 72 queries, 24 updates and latency measurements. Preserve failures and rerun after justified fixes.
- [x] Review specification compliance, then code quality; correct findings with regression tests.
- [x] Run full tests and CLI smoke, verify preservation, record machine-readable results/README and append section 29 to the main design MD.

## File ownership

- Implementation worker: `doc_service/**`, `tests/test_core.py`, `tests/test_regressions.py` and its own red/green logs.
- Coordinator: independent acceptance runner/tests, environment/input/preservation reports, README and main MD update.
- Review workers: read-only inspection and review reports; no input fixture changes.

## Evidence commands (run from this service folder)

```powershell
python -m venv .venv
& ./.venv/Scripts/python.exe -m pip install --no-index --no-deps --require-hashes --find-links ../bundle/wheels -r ../bundle/requirements-lock.txt
& ./.venv/Scripts/python.exe -I -X utf8 ../bundle/verify-bundle.py --output ./reports/input-validation.json
& ./.venv/Scripts/python.exe -X utf8 -m unittest discover -s tests -p 'test_*.py' -v
```

Acceptance outcomes are calculated from current responses, never copied from authored fixture observations. Human demand/time/cost, live AI and deployment remain outside this test.

완료 기록: reports/unittest-02/result.json (61/61), reports/smoke-02/result.json (9/9), reports/delivery-verification.json (19/19). 입력과 기존 파일 2,762개를 보존하고 주 MD 29절을 추가했다. 영속 복구 저널·실시간 AI·현실 효용은 명시한 후속 범위다.
