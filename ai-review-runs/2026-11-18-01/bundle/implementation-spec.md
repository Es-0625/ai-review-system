# C v4 구현 명세

작성된 로컬 합성 시제품 계약이며 실행 결과가 아니다. 같은 이름의 JSON이 기계가 읽는 원본이다.

```json
{
  "spec_id": "P1-R-spec-3-handoff",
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
      "deleted_at": "UTC seconds or null",
      "created_at": "immutable UTC integer seconds at first successful ingest",
      "pre_delete_state": "saved active state or null"
    },
    "metadata": {
      "title": "nonempty <=120 chars",
      "category": "업무보고|회의록|정산내역|미분류",
      "tags": "unique strings max 10, each <=40 chars",
      "history": "append-only edit/undo/restore records while retained: before/after metadata and confirmation sets, actor, UTC applied_at, before/after versions, consumed target_edit_id; erased with content on purge"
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
      "revoked_tokens": "active revocations always win over restored snapshots",
      "lifecycle_rule": "Authoritative current lifecycle and version floor live outside rollback snapshots; deletion cancellation and purge markers contain no document content."
    }
  },
  "operations": [
    {
      "op": "ingest",
      "input": "args={path,client_document_id}; allowlisted asset path only, token-derived owner",
      "output": "doc_id/version=1/state=received; process is a separate explicit request, never auto-run on ingest",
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
      "output": "Before-edit metadata AND confirmations restored into current version+1/history/index, consuming one latest edit; see cancellation_retention_contract.undo",
      "failure": "NOT_FOUND, VERSION_CONFLICT, NO_UNDO, UNDO_EXPIRED; expiry maintenance precedes operation",
      "transition": "owned ready → ready; no version rewind, redo or multi-level undo"
    },
    {
      "op": "delete/undelete",
      "input": "args={doc_id,expected_version}; token-derived owner; see operation_args and cancellation_retention_contract",
      "output": "delete and undelete each increment version; undelete restores pre-delete state except interrupted processing becomes failed; current lifecycle ledger updated",
      "failure": "NOT_FOUND, VERSION_CONFLICT, RETENTION_EXPIRED, NOT_DELETED",
      "transition": "active → deleted → purged at min(original 30d deadline, deletion+24h); undelete only strictly before deadline"
    },
    {
      "op": "backup/restore",
      "input": "args={snapshot_name}; own account namespace; doc_id is invalid; valid unexpired DB/blob/hash manifest required",
      "output": "backup stores consistent versioned snapshot; restore promotes verified staging atomically and gives restored active docs fresh versions; current lifecycle/clock/revocations dominate",
      "failure": "NOT_FOUND, SNAPSHOT_EXISTS, RETENTION_EXPIRED, CORRUPT_SNAPSHOT, RESTORE_INTERRUPTED; failures preserve post-maintenance live state",
      "transition": "isolated snapshot expires at created_at+604800; current deleted/purged documents never revived"
    },
    {
      "op": "tick/revoke",
      "input": "test admin token; tick args={advance_seconds}, revoke args={token}; see operation_args",
      "output": "tick performs due expiry at now>=deadline using original registration/deletion/snapshot clocks; revoke takes immediate effect and is never rolled back",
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
  },
  "cancellation_retention_contract": {
    "contract_id": "P1-R-cancellation-retention-v1",
    "policy_status": "authored_for_synthetic_prototype_not_service_execution",
    "clock": {
      "unit": "integer UTC seconds",
      "initial": "2026-11-11T00:00:00Z",
      "valid_window": "start <= now < expires_at",
      "expiry_comparison": "now >= expires_at",
      "time_source": "repository injected clock; monotonic; persisted outside restorable account snapshots",
      "maintenance": "Apply due expiry before authorized business operation; tick applies global maintenance. Authentication/ownership checks precede document-specific version/expiry details. A denied cross-account request must not expose existence or mutate that account.",
      "priority": [
        "authenticate_and_authorize_scope",
        "apply_due_document_and_backup_expiry",
        "terminal_visibility_and_expired_snapshot",
        "expected_version",
        "eligible_latest_edit_or_deleted_document_or_snapshot",
        "operation_window",
        "atomic_commit"
      ],
      "terminal_rule": "After expiry, get/edit/undo on inactive documents return NOT_FOUND before version checking. An authorized original owner attempting undelete of a known purged document gets RETENTION_EXPIRED before version checking. An expired own snapshot gets RETENTION_EXPIRED; unknown/other-owner objects stay NOT_FOUND.",
      "tie_rule": "original document retention wins over deleted-content expiry; purged document wins over undo eligibility. Expired backup cannot be restored even if its documents remain active."
    },
    "undo": {
      "window_seconds": 604800,
      "start_field": "latest_edit.applied_at",
      "restore_fields": [
        "metadata",
        "user_confirmed_fields"
      ],
      "history_mode": "append_new_version_consume_latest_edit",
      "eligibility": "Owned ready document; latest committed document mutation is an unconsumed metadata edit by this owner; its after_version equals current version. Undo itself, delete, undelete, restore or a new automated mutation invalidates this eligibility. A new edit creates a new single undo opportunity; no multi-level undo or redo.",
      "snapshot_rule": "Copy the entire before.metadata and before.user_confirmed_fields set of that edit exactly. Preserve confirmations from older edits; remove only confirmations introduced by the undone edit.",
      "version_rule": "current version + 1, never rewind to before_version; atomically append undo history with target_edit_id and consume that edit, rebuild ready index",
      "no_change_rule": "Original bytes/name/hash and created_at never change; failed undo writes no business mutation (expiry maintenance may already have run).",
      "errors": {
        "missing_or_other_owner_or_inactive": "NOT_FOUND",
        "version_mismatch": "VERSION_CONFLICT",
        "no_eligible_edit": "NO_UNDO",
        "window_expired": "UNDO_EXPIRED"
      }
    },
    "document_retention": {
      "start_field": "created_at",
      "seconds": 2592000,
      "reset_on_edit_undo_undelete_restore": false
    },
    "delete": {
      "version_rule": "current version + 1",
      "start_field": "deleted_at",
      "store_before_state": true,
      "invalidate_undo": true,
      "effect": "Immediately block get/list/search; retain private document content only until min(created_at+2592000, deleted_at+86400). Mark current processing jobs cancelled and prevent old completion application. No external content access during the grace period."
    },
    "undelete": {
      "window_seconds": 86400,
      "start_field": "deleted_at",
      "deadline": "min(created_at + 2592000, deleted_at + 86400)",
      "version_rule": "current version + 1",
      "invalidate_undo": true,
      "restore_state": {
        "ready": "ready",
        "received": "received",
        "failed": "failed",
        "rejected": "rejected",
        "processing": "failed"
      },
      "effect": "Restore pre-delete metadata/confirmations and immutable original; rebuild index only for ready. Interrupted processing becomes failed with PROCESS_INTERRUPTED and no automatic provider rerun. Keep created_at unchanged; record cancellation of the current tombstone, do not erase deletion audit.",
      "error_expired_or_purged_for_known_owner": "RETENTION_EXPIRED",
      "error_not_deleted": "NOT_DELETED",
      "error_other_owner_or_unknown_id": "NOT_FOUND"
    },
    "backup": {
      "window_seconds": 604800,
      "start_field": "snapshot.created_at",
      "name_rule": "ASCII [A-Za-z0-9_-]{1,64}; token-derived account namespace, never an arbitrary path; existing name returns SNAPSHOT_EXISTS unless identical idempotent request",
      "expiry_error": "RETENTION_EXPIRED",
      "missing_or_other_account": "NOT_FOUND",
      "contents": "Atomically consistent account DB/blob snapshot and sha256 manifest. Version consistency describes the snapshot contents; restore may allocate fresh live document versions.",
      "expired_data": "Erase snapshot payload at expiry. Retain only content-free owner/name/expiry marker to distinguish owner-visible expiry from unknown name."
    },
    "restore": {
      "restore_clock": false,
      "restore_revocations": false,
      "restore_lifecycle_ledger": false,
      "reset_document_created_at": false,
      "blocked_document_revival": false,
      "time_rule": "Never restore the injected clock, created_at, current revocations or authoritative deletion/purge lifecycle ledger from a snapshot.",
      "overlay": "Current deleted/purged documents stay inaccessible; purge/deletion ledger dominates snapshots. A successful undelete cancels that deletion entry, but older backup content cannot reverse subsequent lifecycle events. Reapply original registration deadlines and current token revocations.",
      "version_rule": "For each restored active document allocate max(current_version, snapshot_version, lifecycle_version_floor)+1; preserve the verified metadata/original/owner relation, clear undo eligibility and record restore history.",
      "active_set_rule": "Replace only the authorized account snapshot state atomically; remove live-only active documents absent from the snapshot and record content-free recovery removal with version floor, so earlier completions cannot revive them. Preserve current blocked documents/ledger entries. Snapshot documents whose original registration lifetime elapsed remain purged.",
      "failure_rule": "Validate ownership, unexpired snapshot, manifest, DB/blob consistency and original hashes in staging. CORRUPT_SNAPSHOT or RESTORE_INTERRUPTED leaves live state unchanged relative to post-maintenance baseline; no partial content exposed.",
      "undo_invalidation": true
    },
    "purge": {
      "effect": "Remove document bytes, extracted text, metadata including history content, index and document-specific temp payload; retain only content-free ID/owner/deadline/version-floor/reason ledger and diagnostic codes. Increment document version floor once when purging.",
      "backup_relation": "Existing isolated snapshots may retain content until their own 7-day expiry; restore must apply current deletion/purge ledger. Deleting the live document does not falsely claim immediate physical removal from all backups."
    },
    "idempotency": "Resolve authentication/current scope and due expiry before serving mutation cache. Same actor+request_id+payload may reuse the prior successful response only while it does not expose now-inaccessible content; never reapply the mutation or bypass revocation/purge. Same request_id with different payload gives REQUEST_ID_CONFLICT. get/list/search are current reads, not cached historical content.",
    "test_scope": "All policy vectors are authored expectations, not measured service outcomes. Check before/at/after boundaries without wall-clock sleeps."
  },
  "operation_args": {
    "ingest": {
      "required": [
        "path",
        "client_document_id"
      ],
      "optional": []
    },
    "process": {
      "required": [
        "doc_id",
        "expected_version"
      ],
      "optional": []
    },
    "get": {
      "required": [
        "doc_id"
      ],
      "optional": []
    },
    "list": {
      "required": [],
      "optional": [
        "offset",
        "limit"
      ]
    },
    "search": {
      "required": [
        "query"
      ],
      "optional": [
        "limit"
      ]
    },
    "edit": {
      "required": [
        "doc_id",
        "expected_version"
      ],
      "optional": [
        "title",
        "category",
        "tags"
      ],
      "at_least_one": [
        "title",
        "category",
        "tags"
      ]
    },
    "undo": {
      "required": [
        "doc_id",
        "expected_version"
      ],
      "optional": []
    },
    "delete": {
      "required": [
        "doc_id",
        "expected_version"
      ],
      "optional": []
    },
    "undelete": {
      "required": [
        "doc_id",
        "expected_version"
      ],
      "optional": []
    },
    "backup": {
      "required": [
        "snapshot_name"
      ],
      "optional": []
    },
    "restore": {
      "required": [
        "snapshot_name"
      ],
      "optional": []
    },
    "tick": {
      "required": [
        "advance_seconds"
      ],
      "optional": []
    },
    "revoke": {
      "required": [
        "token"
      ],
      "optional": []
    }
  },
  "argument_rules": {
    "unknown_keys": "INVALID_ARGUMENT; no ignored misspellings",
    "expected_version": "positive integer, not boolean",
    "tick": "test admin only; integer advance_seconds >=0; negative is CLOCK_REVERSED; noninteger/boolean is INVALID_ARGUMENT",
    "list": "defaults offset=0, limit=100; integers offset>=0 and 1<=limit<=100",
    "search": "defaults limit=20; integer 1<=limit<=20; normalization as existing search contract",
    "snapshot": "ASCII [A-Za-z0-9_-]{1,64}; token-derived account namespace, never an arbitrary path; existing name returns SNAPSHOT_EXISTS unless identical idempotent request",
    "assets": "request path is canonical assets/... relative to the bundle root; with --assets BUNDLE/assets remove exactly assets/ prefix before joining. Resolve and reject paths escaping the asset root; compare owner allowlist in documents.json. Do not join assets/assets. Absolute request paths are invalid.",
    "cross_account_errors": "get/edit/undo/delete/undelete/restore of another account or unknown ID/name returns ok=false,state=ready,data=null,error={code:NOT_FOUND,message:Resource not found,retryable:false}; no content or target existence details"
  },
  "request_sequence_refs": [
    "assets/access-request-sequences.json",
    "assets/undo-retention-vectors.json",
    "assets/s12-sequence.json"
  ],
  "implementation_measurement_details": {
    "query_sample": "Execute all 72 provided tasks; compare actual top1 with accepted_document_ids, never replay authored correctness outcomes.",
    "ingestion_sample": "All 120 supported PDFs; elapsed monotonic time from ingest start through explicit process reaching ready, excluding interpreter startup.",
    "percentile": "Nearest rank: sorted durations at 1-based index ceil(0.95*N); report N, environment, start/end boundaries and failures.",
    "failures": "Keep failed attempts and durations in raw results; correctness/execution failures remain failures even with small latency.",
    "search_zero_score": "Exclude zero-score documents; ties among positive scores use doc_id ascending.",
    "human_metrics": "Human workflow time, demand, reservations and actual operating costs remain unmeasured unless separately collected; no substitution with fixture values."
  },
  "quota_accounting": {
    "month": "injected-clock UTC calendar month",
    "monthly_documents": "Successful new ingest counts once; idempotent repeats do not count again; failed ingest does not count.",
    "monthly_queries": "Successfully handled search requests, including no results, count once per request_id; denied/failed requests do not count. Cache does not bypass current visibility or authorization.",
    "storage_bytes": "Current retained immutable originals, including deleted originals before purge; isolated backups reported separately.",
    "thresholds_source": "runtime-contract.json.configuration.initial_user_quota",
    "provenance": "C v4 implementation detail for the existing fixed usage limits, not a real billing policy."
  }
}
```
