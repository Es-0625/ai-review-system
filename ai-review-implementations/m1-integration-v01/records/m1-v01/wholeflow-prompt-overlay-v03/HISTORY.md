# v03 history and preserved evidence

The v02 specification PASS and prior PO-SPEC-001 shared-summary fix remain historical and unchanged. Independent quality review found **PO-QUALITY-001 (Important/P2)**: callback2 could abort the supplied signal after trace readback and still return success. Its CHANGES_REQUESTED verdict is preserved. Original Markdown contains literal question-mark corruption; the English JSON finding is intact, and a separate UTF8 documentation supplement does not change the technical verdict.

| New proof | Scope | Outcome |
|---|---|---|
| `red-v02-cancel` | Untouched v02 and original factory/n05; actual AbortSignal abort at second completion callback | 0/1 intentional failure; one authored local runner; signal aborted but invoke/selected trace/summary passed |
| `green-completion-cancel` | v03 callback2 cancellation, callback1 cancellation, normal success | 3/3; original raw/receipt/counts retained, final selected trace/summary correct |
| `final` | Full frozen v03 suite: retained73 + new3 | See immutable final plan/result/TAP |

All new proof directories are single use and retain failures. Their exact source bytes/hashes, command/count, TAP/stdout/stderr/exit, source rereads, local call journals, fixture origins, and `completion-observation.json` records distinguish authored simulation from actual model execution. Historical old passes are not counted as fresh v03 evidence.

The only production edit is the shared post-completion signal guard in `factory.mjs` and both call sites. General block, schema/role hashes, APIs, M07/other policies, original finish/receipt/count contracts, and v02 canonical status derivation remain unchanged. On late cancellation a formerly saved passed stage is preserved while a new failed trace becomes the final selected summary reference. No historical file is overwritten.

The original v01/v02 code, proof/failure records, and review documents remain bound by explicit preservation references. There are no old generated proof/fixture directory copies. No actual model/auth/probe/prepare/execute/network/publication or controller/report integration occurred. All approval/M1 invariants remain unchanged.
