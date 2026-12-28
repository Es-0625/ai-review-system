# Local validation handoff

Implementation handoff status: **DONE_WITH_CONCERNS — ready for independent review and parent final source-bound full suite**. All work is confined to this new package. Original C29/C30/frozen/old156 sources and GitHub were not changed by this implementation task.

## Implemented

- Direct guarded `createN05Transport` app-server adapter; no old156 factory permission and no second prompt overlay.
- One shared real transport artifact writer/parser for live and explicit synthetic replay; immutable raw output/receipt capture, runtime/isolation/owned-process/fresh-thread checks, unknown counts retained.
- Fixed 57-observation / 84-role schedule with the existing A-before-B barrier, automatic contract checks, fixed expectation checks, readiness/attributes/nonblocking/source checks, separate expectation concerns, and preserved C30 invalidation/final audit.
- Inactive preparation; final source/dependency closure; designated full-suite local proof; separate future probe producer and evaluation grant/control; exact new run/runtime/source/probe references. No arbitrary age TTL; ordered timestamps and explicit expiry/revocation are checked.
- Immutable host request and atomic exclusive producer/submission publication; exact material/dispatch binding; all-eight-row host records; A non-M06 rows diagnostic and B all-eight correspondence required; waiting/pause/cancel/source/integrity checks without automatic timeout pass or retry.
- Practical CLI and host draft instructions. Origin/identity remain honest trusted local assertions, not authentication or semantic-truth proofs.

## Preserved verification sequence

All commands ran from this package. `P` below is the existing no-model preload argument:

```text
--import ../wholeflow-attribution-preflight-v01/tests/no-model.mjs
```

| Exact command after `node P` | Preserved log | Result |
|---|---|---|
| `--test tests/presence.test.mjs` | local-checks/red-presence-v01.log | 0/1; expected missing entrypoint |
| `--test tests/connection.test.mjs` | local-checks/red-connection-v01.log | 0/6; expected missing implementation |
| `--test tests/authority.test.mjs` | local-checks/red-authority-v01.log | 0/4; expected missing new authority producer/guards |
| `--test-isolation=none --test tests/connection.test.mjs tests/authority.test.mjs` | local-checks/green-attempt-v01.log | 10/10; includes full synthetic 57/57 observations and 84 role receipts, approximately 225 seconds for full replay |
| `--test-isolation=none --test tests/receipts.test.mjs` | local-checks/red-receipts-v01.log | 5/7; positive live receipt shape exposed descriptor/path bug; fixed |
| `--test-isolation=none --test tests/receipts.test.mjs tests/authority.test.mjs` | local-checks/green-receipts-v01.log | 11/11 |
| `--test-isolation=none --test tests/assessment.test.mjs tests/inbox.test.mjs tests/report.test.mjs` | local-checks/green-assessment-v01.log | 22/23; new inbox test syntax error retained |
| `--test-isolation=none --test tests/inbox.test.mjs` | local-checks/green-inbox-v02.log | 12/12 after syntax correction |
| `--test-isolation=none --test tests/proof.test.mjs` | local-checks/red-proof-v01.log | 2/4; omitted designated tests and mismatched original TAP log accepted, then fixed |
| `--test-isolation=none --test tests/proof.test.mjs tests/gates.test.mjs` | local-checks/green-guards-v02.log | parse failure from edit; retained |
| same command | local-checks/green-guards-v03.log | 24/24 |
| `--test-isolation=none --test-reporter=tap --test tests/authority.test.mjs tests/assessment.test.mjs tests/inbox.test.mjs tests/proof.test.mjs tests/receipts.test.mjs tests/report.test.mjs tests/guard.test.mjs tests/presence.test.mjs` | local-checks/targeted-final-v01.tap | 61/61 |
| `--test-isolation=none --test tests/receipts.test.mjs` | local-checks/red-owned-receipt-v01.log | 7/8; outer/source owned-process mismatch accepted, then fixed |
| `--test-isolation=none --test-reporter=tap --test tests/receipts.test.mjs tests/gates.test.mjs tests/inbox.test.mjs` | local-checks/targeted-final-v02.tap | 42/42; includes pending partial write vs complete malformed inbox and final tamper invalidation |
| `--test-isolation=none --test tests/proof.test.mjs` | local-checks/red-log-encoding-v01.log | 12/14; UTF16 original log decoding and filtered-command rejection, then fixed |
| `--test-isolation=none --test-reporter=tap --test tests/proof.test.mjs` | local-checks/green-log-encoding-v02.tap | 14/14 |

The passing tests assert the active no-model preload and empty forbidden-operation list. Model/runtime/probe/auth/network execution was not performed. Positive live-receipt tests are explicitly local shape fixtures; they do not certify a real live session. PowerShell redirection saved some original logs as BOM UTF16LE. The proof reader now handles UTF8 and BOM UTF16LE directly while preserving the original log bytes/hash.

## Final parent check

No second broad full replay was run after later narrow fixes; the parent owns the final combined check after independent review. Run all current test files against the final source (expected 90 test cases; verify from the actual final TAP result):

```powershell
node --import ../wholeflow-attribution-preflight-v01/tests/no-model.mjs --test-isolation=none --test-reporter=tap --test tests/*.test.mjs
```

Freeze with `buildSourceManifest({outputFile})` before this command. Preserve the exact original log, command and exit code. Then `writeLocalProof({sourceManifestRef,logFile,outputFile,command,exitCode})` and `prepareInactive({directory,runId,sourceManifestRef,localProofRef,runtimeSelectionRef})` may be called. Prepared output must be a new directory under this package, such as `prepared-v01`. These are safe preparation operations; they do not execute environment/probe/evaluation or grant authority.

The parent should not publish raw local-checks artifacts or confuse synthetic guard-test proof fixtures with the final local execution proof. Final source closure was 588 entries before this handoff document was added; regenerate it rather than relying on that intermediate count. It includes the current package, frozen material, original active/source dependencies, low-level import-time runtime-selection JSON, and preload. Source changes after freezing invalidate preparation.

## Sources and limits

Selectively copied source: old local connector `core.mjs`, `materials.mjs`, `assessment.mjs`, `report.mjs`, `index.mjs`, `dependency-pins.json`; synthetic fixture definitions and pure report tests. Adapted copies are only in this new package. Read-only references: C30 RESULT; C29 frozen plan/manifest/source pins; stage contract and F01 validator; attribution prompt preparation; generic dispatch `n05.mjs`, appserver/runtime; prompt-overlay receipt verifier; old preflight evaluation binding/runtime-selection/no-model preload; environment evidence checker. The exact transitive closure is produced by the new manifest API.

Actual live execution, authentication, environment/probe receipt production, real host semantic judgment and user-final verification remain intentionally unperformed. The future live path is connected and guarded, but local fixture tests cannot establish actual provider availability or semantic accuracy. Host approval and host-AI records rely on a trusted local producer; byte matching cannot authenticate a user or prove a judgment true. No completed role is retried or resumed after a held run.

R3_B=undetermined; user_final=not_run; approval_expanded=false; M1_complete=false; closed_trial_resume=false. Old156 remains108valid/1invalid/0unavailable/47not_run.
