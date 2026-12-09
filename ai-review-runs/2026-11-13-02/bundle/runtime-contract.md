# C v4 실행 환경·인터페이스

작성된 로컬 합성 시제품 계약이며 실행 결과가 아니다. 같은 이름의 JSON이 기계가 읽는 원본이다.

```json
{
  "runtime_id": "P1-R-runtime-3-handoff",
  "os": "Windows x64, single local process, no network listeners or outbound calls",
  "python": "3.12.10",
  "third_party_dependencies": [
    {
      "name": "PyMuPDF",
      "version": "1.28.2",
      "purpose": "PDF type, encryption, page and text extraction"
    }
  ],
  "stdlib_dependencies": [
    "argparse",
    "json",
    "sqlite3",
    "pathlib",
    "hashlib",
    "uuid",
    "tempfile",
    "shutil",
    "zipfile",
    "unicodedata",
    "datetime",
    "unittest"
  ],
  "components": [
    "doc_service.__main__: JSON-lines CLI",
    "auth: fixture token to actor",
    "ingest/extract: PyMuPDF",
    "provider: recorded metadata adapter",
    "repository: SQLite/private immutable blobs",
    "search: lexical token scoring",
    "retention/recovery: staged snapshots and injected clock"
  ],
  "transport": "stdin UTF-8 JSON object one per line; stdout one response object per line; stderr diagnostic without document content; exit 0 all requests handled, 2 malformed envelope/startup config, per-request failures use ok=false",
  "token_map": {
    "synthetic-P01-token": "P01",
    "synthetic-P02-token": "P02",
    "synthetic-P03-token": "P03",
    "synthetic-P04-token": "P04",
    "synthetic-P05-token": "P05",
    "synthetic-P06-token": "P06",
    "synthetic-P07-token": "P07",
    "synthetic-P08-token": "P08",
    "synthetic-P09-token": "P09",
    "synthetic-P10-token": "P10",
    "synthetic-P11-token": "P11",
    "synthetic-P12-token": "P12"
  },
  "test_admin_token": "synthetic-admin-token",
  "configuration": {
    "asset_root": "bundle/assets supplied by --assets; request path assets/... is relative to bundle root",
    "state_root": "./.state-p1r",
    "provider": "recorded",
    "clock": "2026-11-11T00:00:00Z",
    "network": "disabled",
    "initial_user_quota": {
      "monthly_docs": 100,
      "monthly_queries": 1000,
      "storage_bytes": 524288000
    }
  },
  "entrypoint_to_implement": "python -m doc_service --assets ./assets --state-dir ./.state-p1r --provider recorded --clock 2026-11-11T00:00:00Z",
  "tests_to_implement": "python -m unittest discover -s tests -p test_*.py; test engine sends the fully specified request/scenario vectors and checks gold, ownership, transitions, history and retention boundaries",
  "current_asset_check_command": "python -I -X utf8 verify-assets.py --output ../p1r-bundle-check/asset-validation.json",
  "current_asset_check_status": "C v4 checks must be run from this bundle; historical C v3 checks are references only. No doc_service exists.",
  "request_example": {
    "request_id": "req-001",
    "token": "synthetic-P01-token",
    "op": "ingest",
    "args": {
      "path": "assets/pdf/D001.pdf",
      "client_document_id": "D001"
    }
  },
  "response_example": {
    "request_id": "req-001",
    "ok": true,
    "state": "received",
    "data": {
      "doc_id": "D001",
      "version": 1
    },
    "error": null
  },
  "installation_boundary": "기록한 Python/PyMuPDF는 현재 작업 호스트에서 확인했다. 새 호스트에서는 동일 버전 설치가 필요하다. 모델 가중치·API key·유료 서비스는 이 기록 재생 시제품에 필요하지 않다.",
  "not_executed": [
    "doc_service implementation",
    "live AI inference",
    "real customer tasks",
    "measured latency/usage costs",
    "service security tests",
    "public deployment",
    "C v4 review-agent full run"
  ],
  "s12_test_harness": {
    "sequence_ref": "assets/s12-sequence.json",
    "target": "doc_service.jobs.complete_job",
    "adapter_is_test_only": true,
    "public_cli_operation_added": false,
    "execution": "unittest in one process; use fresh isolated state for this sequence; ordinary requests use the same dispatcher as the JSON-lines CLI. No wall-clock sleep or concurrent process required.",
    "capture_next_completion": "Install a one-shot observer for the next owned D001 process. Deep-copy the actual completed envelope immediately before the normal handler call, bind initial_completion and initial_process.job_id, then allow the normal handler to commit.",
    "redeliver_completion": "Pass the exact saved envelope to the production completion handler without rerunning extraction/provider. Return its actual outcome; adapter must not implement version checks itself.",
    "inspect_state": "Snapshot document, metadata, confirmations, original SHA-256, edit history, index, and original job record after edit; compare after each redelivery. Ignore only content-free diagnostic logs.",
    "ingest_setup": "For this sequence ingest returns received/version 1; process is the next explicit request. The response-example contract remains the same.",
    "not_executed": "This is an interface/test contract to implement later; no doc_service or test adapter has been implemented or executed."
  },
  "policy_ref": "cancellation-retention-policy.json",
  "request_sequence_refs": [
    "assets/access-request-sequences.json",
    "assets/undo-retention-vectors.json",
    "assets/s12-sequence.json"
  ],
  "snapshot_argument": "snapshot_name scoped to token-derived owner; never doc_id or arbitrary host path",
  "portable_environment": {
    "python_requirement": "CPython 3.12.10 Windows x64 installed separately",
    "wheel_install": "python -m pip install --no-index --no-deps --require-hashes --find-links wheels -r requirements-lock.txt",
    "validation": "python -I -X utf8 verify-bundle.py --output ../p1r-bundle-check/bundle-validation.json",
    "Pillow_required": false,
    "portability_claim": "Test same-host relocated bundle in fresh venv without system site packages; no claim of a different host or OS."
  },
  "request_vector_harness": {
    "entrypoint": "same production dispatcher as JSON-lines CLI",
    "isolation": "Every sequence starts with a fresh store, initial runtime clock and no existing documents/snapshots.",
    "expected_semantics": "expected fields are assertions against actual responses or read-only repository inspection, never canned service output. Unknown expectation key fails the test. business_state_unchanged compares full document/metadata/confirmations/history/index/blob/job/snapshot state except content-free diagnostics and explicitly due expiry maintenance.",
    "no_mock_authorization_or_undo": true,
    "time": "Use actual admin tick request, never mutate production clock directly or sleep.",
    "not_executed": true
  }
}
```
