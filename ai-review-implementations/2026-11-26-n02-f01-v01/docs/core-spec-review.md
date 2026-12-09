# N02 F01 core specification review

2026-11-26 · F01-CONTRACT-0.3 · Independent read-only implementation review.

**Final scoped verdict: passed after correction and independent re-verification.** S1–S3 are resolved in the reviewed core snapshot. The fresh full core suite passed 57/57, and all seven independent follow-up reproduction branches passed. No remaining critical/important blocker was identified in this N02 core review. This does not certify the separately owned transport or N03 semantic accuracy/consistency evaluation.

**Initial verdict (preserved history): not passed. Three important, reproducible defects required correction before live execution.** The initial core suite passed 51/51 tests, including the newly added failed-transport observation test. Those tests did not resolve the additional cases documented below. The locations and observations in S1–S3 describe that original snapshot; the correction evidence is recorded separately at the end.

Scope: `src/*.mjs`, `tests/core*.mjs`, shared synthetic fixtures, `docs/core-api.md`, `docs/core-coverage.md`, and the copied authoritative contract README/prompts, execution policy, and control/fault cases. No implementation or transport files were edited, no installation or model calls were made, and no natural-language quality automation or N03 evaluation requirements were added.

## Initial important findings — subsequently resolved

### S1 — An unresolved failed change can recover stale handoff permission without a new valid result

- **Location:** `src/workflow.mjs:137–141` returns `latestReports` on reuse; failure paths do not invalidate that previous report's current handoff permission. `src/display.mjs:26` renders the old effective F01 status without checking the unresolved held workflow state.
- **Contract:** README §2.1 requires an actual resume or evidence resolving a hold; §6.4 preserves the previous ready as history when the goal changes; §8.2 blocks handoff after failed validation; V16/§8.4 require the displayed state to match the actual accepted/control state.
- **Reproduction:** accept a valid `ready_for_review` seed; submit a direct-user `user_change` with fresh source text and return malformed model JSON; then submit `no_new_input` using the exact state returned by the failed turn.
- **Observed:** the change returns `control_notice/validation_failed`, `workflow_state=held`. The next event makes no new call but returns `kind=reuse`, the old `report.handoff.eligible=true`, and a display saying “다음 검토를 시작할 만큼 목표와 핵심 조건을 정리했습니다.” and “다음 아이디어 검토로 전달할 수 있습니다.” The returned state still says `held`. The total adapter calls remain two.
- **Impact:** a caller can hand the old goal to the next stage as currently valid, despite the changed goal never producing a valid accepted result. The same stale-report path is relevant to execution failures and unresolved delivery holds.
- **Required correction:** preserve the accepted prior summary, but persist the current blocking observation and keep reuse/handoff/display consistent until a permitted later event actually resolves it. Do not overwrite the historical successful report or manufacture a new understanding result.

### S2 — A malformed known semantic failure becomes nonblocking unavailable

- **Location:** `src/workflow.mjs:20–27`, especially the downgrade in line 26, followed by adoption at lines 180–184.
- **Contract:** README §8.1 says a known semantic failure is `failed`; §8.2 explicitly blocks adoption and onward delivery for known `semantic=failed`.
- **Reproduction:** process a valid ready seed with this trusted review value:

```js
{
  status: 'failed',
  reviewer: 'synthetic reviewer',
  findings: [{
    id: 'M01',
    result: 'failed',
    refs: null,
    detail: 'Known semantic mismatch; malformed refs field.'
  }]
}
```

- **Observed:** the malformed finding is dropped, `semantic.status` becomes `unavailable`, `adoption.accepted=true`, revision becomes 1, and `handoff.eligible=true`.
- **Impact:** a record-format defect removes an explicitly known failure. This is a gate/normalization defect, not a request to automate semantic judgment.
- **Required correction:** an explicitly supplied failed status or an identifiable failed finding must continue to block adoption, even if the surrounding review record is malformed. Preserve/report the malformed evidence without promoting that result to an allowed state.

### S3 — Reusing an unconfirmed question ID creates an unusable question log

- **Location:** `src/contract.mjs:238` only rejects an ID from a prior `sent` question; `src/workflow.mjs:218` appends another log entry for the same ID.
- **Contract:** README §4.1 requires unique question IDs within the request; §5.3 defines newly proposed question IDs; V02 requires uniqueness; §6.2 distinguishes a delivery problem from new question generation and forbids automatic delivery retries.
- **Reproduction:** accept a valid clarifying seed with `Q001` and a synthetic sink returning `not_sent`; submit an explicit direct-user `resume` with the current state; return another otherwise-valid clarifying seed using `Q001`, with the sink now returning `sent`; then submit `no_new_input` using `getState()`.
- **Observed:** the resumed output receives `automatic=passed` and is adopted. Its question log contains both `Q001/not_sent` and `Q001/sent`. The next event fails V02 (`Duplicate logged question ID`) and V04 (`Question log changed without delivery record: Q001`), returning `input_incomplete`. A caller cannot supply a unique log without violating the binding to that internally created state.
- **Impact:** an ordinary delivery-failure/resume sequence corrupts the connector's trusted question identity ledger and prevents the conversation from continuing.
- **Required correction:** reject already-logged IDs for newly proposed questions, or deliberately preserve one question identity if an explicit delivery-resumption path is implemented. No automatic retry is required by this review.

## Verification and boundaries

Executed from the N02 directory:

```powershell
node --test tests/core-contract.test.mjs tests/core-workflow.test.mjs
```

Observed: exit 0; 51 tests, 51 passed, 0 failed. Each S1–S3 case was also run independently with the real `ArtifactStore`, `createWorkflow`, default validator, and synthetic in-process adapters/sinks. Temporary test artifact directories were removed after checking that their resolved paths were under `tests`. The reproductions did not alter the implementation or test source.

Confirmed existing behavior includes the exact twelve output fields, six states and completion IDs; append-only byte artifacts and actual SHA-256 bindings; independent runtime/accepted-state/delivery relationships; normal failed/unavailable checker gates; explicit record-only and enforced combinations; no model invocation for waiting/pause/cancel; in-flight cancellation suppression; preservation of ready when a later execution budget gate applies; and separate semantic-status disclosure. These observations are limited to the inspected implementation and synthetic tests. They are not N03 accuracy/consistency evaluation, proof of natural-language correctness, or confirmation of a live transport.

At the initial review, the final spec verdict was withheld until S1–S3 were corrected and their focused cases plus the complete core suite were rerun.

## Correction review and independent verification

The implementation owner corrected the core and added regression tests. This reviewer then reread the changed implementation/tests/API documentation and independently reran the full command above: **exit 0; 57 tests, 57 passed, 0 failed**. The owner's red/green logs (`records/core-red-spec-01.log`, `core-red-spec-02.log`, `core-red-spec-03.log`, `core-green-spec-01.log`, and `core-spec-fixed-verification.log`) are supporting implementation history; the verdict here also relies on this reviewer's fresh execution.

| Finding | Inspected correction | Independent observed result |
|---|---|---|
| S1 | `workflow.mjs:97` stores unresolved control blocks; lines 129–153 track an unassessed change and suppress reuse; lines 181–185 retain execution failures; line 225 clears pending state only upon adoption. `display.mjs:26` distinguishes a pending assessment from a current ready result. | Original ready → changed goal → malformed output → no-input sequence now remains held with handoff false and a labeled previous valid summary. An additional exhausted-budget event followed by a permitted runtime observation still does not clear the unresolved failure. The equivalent execution-failure path remains `execution_failure` with no extra invocation. A changed goal blocked before the call also stays held after the budget clears. |
| S2 | `workflow.mjs:22–23` recognizes a failed status or finding before validating review-field shape; lines 202–204 preserve the supplied review observation separately before normalization. | The original malformed-ref failure stays `semantic=failed`, revision 0, adoption false, handoff false. The stored observation equals the supplied object. The same holds for `status=failed/findings=null` and for an unavailable headline containing an identifiable failed finding with malformed refs. |
| S3 | `contract.mjs:238` reserves every logged question ID, including `not_sent`, before adoption. | Original failed-delivery → explicit resume → reused `Q001` now fails V08 before a second delivery attempt. Revision stays 1 and the log contains exactly one question. The next no-input event passes its input check and reports the preserved validation hold, rather than a duplicate-log/input-binding error. |

Seven independent synthetic branches were executed: three S1 branches, three S2 shapes, and the S3 continuation. The full suite additionally verifies that a runtime-only restriction on an unchanged ready can clear without a new model call. Thus the correction preserves the contract's distinction between an unresolved new assessment and a resolved execution-only restriction. No new live/model calls were made by this review.

Reviewed file SHA-256 values:

| File | SHA-256 |
|---|---|
| `src/artifacts.mjs` | `fe1239e42b50f8ef106d4c3ff7a7ffc1121d93bcd0937a1b97567c5c1599eeb1` |
| `src/contract.mjs` | `727f258b8158c749bb86d557a472d471bbce596b2eea148aba13bca5512430f1` |
| `src/display.mjs` | `6dc1357d37b04b8bf30d2c4eef29b9287c3d42deb989c40b5a2e0dbcd8aca30b` |
| `src/workflow.mjs` | `b20179968134a0694c6785b30678d3f3e2fc64c0227eb3887925de67954918e9` |
| `tests/core-contract.test.mjs` | `cdf3d316bf990de6c840c6dc5653d2960e4fec34146970bd98e63d025be627a2` |
| `tests/core-workflow.test.mjs` | `d55d36b17dd81a34acc92a0198d517e581eb601ea7f7677ebb09847c2bc7f627` |

All original findings and their initially failing observations remain above as history. This reviewer changed only this review document; implementation corrections belong to the core implementer.
