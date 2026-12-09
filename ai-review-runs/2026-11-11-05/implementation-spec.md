# 사례 C v3 구현 명세

가상 사례의 제공 입력이며 서비스 구현물이나 최종 실행 프롬프트가 아니다. S12 관련 보완만 반영했다.

```json
{
  "spec_id": "P1-R-spec-2-s12",
  "target": "Offline single-host CLI document service prototype using recorded AI responses",
  "scope": "합성 한국어 텍스트 PDF와 고정 가상 계정만 사용한다. AI provider 경계/기록 재생·등록/확인/수정/검색/삭제/복구를 구현한다. 실시간 AI 추론과 제품 배포는 제외한다.",
  "supported_input": {
    "mime": "application/pdf",
    "pages": [
      1,
      10
    ],
    "max_bytes": 5242880,
    "encoding_after_extraction": "UTF-8",
    "reject": [
      "encrypted PDF",
      "image-only PDF",
      "empty/partial extraction",
      "non-PDF",
      "over page/byte limits"
    ]
  },
  "request_schema": {
    "required": [
      "request_id",
      "token",
      "op",
      "args"
    ],
    "request_id": "nonempty string; same user+request_id+same payload is idempotent",
    "token": "one of the synthetic fixture tokens; resolves actor from runtime token map; unknown/null gives UNAUTHENTICATED",
    "op": "ingest|get|list|process|search|edit|undo|delete|undelete|backup|restore|tick|revoke",
    "args": "operation-specific object"
  },
  "response_schema": {
    "required": [
      "request_id",
      "ok",
      "state",
      "data",
      "error"
    ],
    "ok": "boolean",
    "state": "document/job state or ready for stateless calls",
    "data": "object or null",
    "error": "null or {code,message,retryable}; never includes another account content"
  },
  "entities": {
    "document": {
      "doc_id": "D001–D120 fixture IDs or generated UUID for a new allowed fixture",
      "owner_id": "token-derived P01–P12",
      "original_sha256": "immutable original bytes digest",
      "version": "integer starting at 1",
      "state": "received|processing|ready|failed|rejected|deleted|purged",
      "user_confirmed_fields": "set of title/category/tags",
      "deleted_at": "UTC seconds or null"
    },
    "metadata": {
      "title": "nonempty <=120 chars",
      "category": "업무보고|회의록|정산내역|미분류",
      "tags": "unique strings max 10, each <=40 chars",
      "history": "versioned before/after; actor and timestamp"
    },
    "job": {
      "job_id": "UUID",
      "owner_id": "actor scope",
      "document_version": "snapshot at start",
      "step": "extract|metadata|index",
      "failure": "typed error; no partially ready index"
    },
    "tombstone": {
      "doc_id": "deleted ID",
      "owner_id": "original owner",
      "deleted_at": "clock",
      "revoked_tokens": "active revocations always win over restored snapshots"
    }
  },
  "operations": [
    {
      "op": "ingest",
      "input": "args={path,client_document_id}; allowlisted asset path only, token-derived owner",
      "output": "doc_id/version/state=received then process; existing same request returns original response",
      "failure": "UNAUTHENTICATED, FORBIDDEN, INVALID_PATH, UNSUPPORTED_FORMAT, LIMIT_EXCEEDED; no successful document on reject",
      "transition": "new → received; interrupted copy staged under private temp, next same request cleans/retries without duplicate"
    },
    {
      "op": "process",
      "input": "args={doc_id,expected_version}; owned received/failed document",
      "output": "state=ready only after extraction, schema-valid metadata and index transaction",
      "failure": "UNSUPPORTED_ENCRYPTED/SCAN or EXTRACT_FAILED, PROVIDER_FAILED/REPLAY_ENTRY_MISSING, INDEX_FAILED; state=rejected for unsupported else failed; non-ready docs never searchable",
      "transition": "received/failed → processing → ready/failed/rejected; no original byte edits"
    },
    {
      "op": "get/list",
      "input": "owned doc_id or pagination offset/limit<=100",
      "output": "current state/version, original hash, metadata; get permits original only if active authorization",
      "failure": "not-owned/deleted/purged IDs produce NOT_FOUND without revealing existence",
      "transition": "read only"
    },
    {
      "op": "search",
      "input": "args={query,limit<=20}; split NFKC normalized lowercased Unicode query by whitespace, ignore generic token 문서",
      "output": "only owned ready docs, score exact token occurrences across text/title/category/tags; descending score then doc_id ascending; top1 checked against gold",
      "failure": "EMPTY_QUERY or UNAUTHENTICATED; other accounts never candidates",
      "transition": "read only; same basic search engine for all comparison arms"
    },
    {
      "op": "edit",
      "input": "args={doc_id,expected_version,title?,category?,tags?}; owned ready doc",
      "output": "version+1 and history row; supplied fields marked user confirmed; index transaction updated",
      "failure": "VERSION_CONFLICT, INVALID_METADATA; original unchanged",
      "transition": "ready → ready; changed fields win over concurrent automatic job; stale job cannot overwrite"
    },
    {
      "op": "undo",
      "input": "args={doc_id,expected_version}; undo latest same-user metadata edit only",
      "output": "prior metadata copied to new version and history; original unchanged",
      "failure": "NO_UNDO or VERSION_CONFLICT; no silent no-op success",
      "transition": "ready → ready, new version"
    },
    {
      "op": "delete/undelete",
      "input": "owned doc_id/version; undelete within 24h and not purged",
      "output": "delete records tombstone and immediate read/search block; undelete restores same document with new version",
      "failure": "NOT_FOUND, RETENTION_EXPIRED or VERSION_CONFLICT; cannot undo permanent purge",
      "transition": "active → deleted → purged after 24h; deleted → ready only before purge"
    },
    {
      "op": "backup/restore",
      "input": "owned account snapshot name; restore requires intact sha256 manifest and consistent DB/blob versions",
      "output": "staged verified snapshot promoted atomically; current tombstones and revoked tokens reapplied; original hashes and owner map verified",
      "failure": "CORRUPT_SNAPSHOT or RESTORE_INTERRUPTED leaves live state unchanged; no partial content exposed",
      "transition": "backup isolated; retention 7d; restore cannot revive deleted content or revoked access"
    },
    {
      "op": "tick/revoke",
      "input": "test admin token; monotonic UTC clock advance or token ID; no wall-clock override outside test mode",
      "output": "purge expired active docs after 30d and deleted content after 24h, backups after 7d; revocations effective immediately",
      "failure": "FORBIDDEN, CLOCK_REVERSED; ordinary users cannot advance time or alter identities",
      "transition": "deterministic retention boundaries for tests"
    }
  ],
  "provider": {
    "mode": "recorded_response_replay",
    "contract": "metadata(doc_id,version,text) -> {title,category,tags}; lookup assets/metadata.json by doc_id/version; no network, no hidden weights, no generated observations",
    "missing_policy": "unknown key returns REPLAY_ENTRY_MISSING and document failed; no fallback fabricated metadata",
    "scope_limit": "이 adapter는 기록된 응답을 재생하는 시제품의 구체 구현 대상이다. 실제 AI 추론 adapter나 그 품질/비용을 구현·검증했다고 말하지 않는다."
  },
  "storage": "SQLite metadata/history/jobs with owner columns and atomic transactions; immutable blobs keyed by sha256 under private account directory; index only ready versions; relative path resolution must remain under asset/state roots; logs store IDs/state/error only, no document content.",
  "ui_boundary": "이번 시제품은 JSON-lines CLI다. received/processing은 대기/처리중, failed/rejected는 이유·재시도 가능성, ready는 제안 메타데이터와 사용자 확정 여부를 출력한다. 별도 웹 화면은 요구하지 않는다.",
  "acceptance": "E0 C1–C6는 합성 시나리오 판단 기준이다. 구현 후에는 E8 PDF·gold/metadata·S01–S16·U01–U24와 명세상 상태/원문불변을 실제 실행 검증한다. 기록된 과거 반환 오류를 의도적으로 재현할 필요는 없으며 검색은 gold와 E0 문턱을 사용한다. E8의 가상 시간·비용은 새 실측으로 둔갑시키지 않는다.",
  "s12_completion_contract": {
    "contract_id": "S12-delayed-completion-v1",
    "sequence_ref": "assets/s12-sequence.json",
    "interpretation": "Initial version-1 completion is applied normally, then the same captured completion envelope is redelivered after a ready-state user edit. This is a delayed duplicate completion, not a new ready-state process or live inference.",
    "completion_handler": "doc_service.jobs.complete_job",
    "capture_policy": "copy_envelope_and_allow_original_commit",
    "redelivery_provider_calls": 0,
    "guard_order": [
      "authorize_and_check_active",
      "reject_stale_version",
      "ignore_already_applied_job",
      "commit_matching_processing_job"
    ],
    "stale_policy": {
      "outcome": "stale_ignored",
      "unchanged": [
        "document",
        "metadata",
        "version",
        "original_blob",
        "history",
        "index",
        "job_record"
      ],
      "mark_current_document_failed": false
    },
    "same_version_applied_policy": "duplicate_ignored; no state writes",
    "matching_job_policy": "Same owner/doc/version with processing document and unapplied job: atomically write metadata/index and mark ready/applied. Initial process does not increment document version.",
    "atomicity": "Authorize, inspect active document and job version, and commit or ignore in one repository transaction. A stale completion must not overwrite any field, undo user confirmations, append edit history, change index, or mark the newer document failed.",
    "auth_boundary": "Never apply a completion to another owner/doc, deleted/purged document, or revoked authorization. These checks precede version checks. S12 uses a valid active P01 fixture.",
    "cli_boundary": "No public operation is added. process still starts only on received/failed; edit only on ready. The test adapter must call the same completion handler used by normal process, not an alternative mock or a no-op implementation.",
    "coverage_limit": "Tests duplicate delivery of a previously applied old-version completion after edit. Does not claim all first-completion race interleavings or general ready-document reprocessing are covered."
  }
}
```
