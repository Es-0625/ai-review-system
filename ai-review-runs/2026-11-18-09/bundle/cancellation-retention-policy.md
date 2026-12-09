# C v4 수정/삭제 취소·복원·만료 정책

작성된 로컬 합성 시제품 계약이며 실행 결과가 아니다. 같은 이름의 JSON이 기계가 읽는 원본이다.

```json
{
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
}
```
