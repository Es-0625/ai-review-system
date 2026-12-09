# N02 F01 core code quality review

2026-11-26 · F01-CONTRACT-0.3 · Independent read-only quality review after the core specification review.

**Final scoped verdict: passed after correction and independent re-verification.** Q1–Q3 are resolved in the final snapshot identified below. The reviewer reran the complete core suite (**63/63 passed**) and six independent reproduction branches. No remaining important core quality blocker was identified within this review's scope. This verdict does not certify the separately owned transport, a live model run, or N03 semantic accuracy/consistency.

**Initial verdict: changes requested before live development execution.** The fresh core suite passes 57/57, but two additional lifecycle/control defects and one display defect are reproducible. Q1 and Q2 require correction before live execution. Q3 is a narrow accuracy-of-display correction; it does not show an adoption or delivery bypass. This is N02 implementation review, not N03 formal semantic accuracy/consistency evaluation.

Scope: `src/*.mjs`, `tests/core*.mjs`, shared synthetic fixtures, core API/coverage/spec-review documentation, and the copied contract README/prompts/execution policy. Transport is separately owned and is not reviewed here. Only this review document is changed by this reviewer. No installation, actual model calls, new agents, source edits, or changes to baseline material were performed.

## Q1 — Reusing an old resume source releases a newer pause

**Priority: important; fix before live execution.**

- **Location:** `src/workflow.mjs:65–66` clears the pause based on a direct-user source without requiring new source evidence. The fresh-input check at lines 129–132 runs afterwards, and line 142 applies its no-fresh-input branch only to `user_reply` and `user_change`, not `resume`.
- **Contract:** README §2.1 requires a new explicit resumption before continuing after user pause; §4.1 defines `event.source_ids` as the sources for the new event. This is a source/event lifecycle check, not a request for natural-language command recognition.
- **Reproduction:** accept a valid ready seed; record `pause1`; process T002 with a fresh direct-user `RESUME1` source and `event.kind=resume`; record a later `pause2`; then process T003 with current revision/previous state but the same already-used `RESUME1` source and no new source lines. Keep the independently supplied runtime at the normal allowed state, as in the existing explicit-control-latch tests.
- **Observed:** T003 returns `kind=model_output`, `automatic=passed`, `adoption.accepted=true`, `handoff.eligible=true`, and `state.control=none`. Total synthetic adapter invocations rise from two to three. The prior accepted source history already contains `RESUME1`; the later pause has no new user resumption.
- **Impact:** changing a turn ID can replay prior resumption evidence to release a newer pause and start another model invocation. The same no-fresh-input omission permits unnecessary repeated resume calls even when no pause is active.
- **Required correction:** bind a resume to valid fresh direct-user evidence before it releases a latch or starts a new call, preserving the existing control-generation protection against a pause arriving during a resumed call. A caller must be able to reuse genuinely pending, not-yet-consumed resume evidence when other gates have prevented its use; no replay scheduler or durable restart feature is requested.
- **Regression expectation:** the above replay retains `pause2`, makes no third call, and cannot hand off; a genuinely new later direct-user resume still succeeds under allowed runtime gates.

## Q2 — A malformed sources field escapes validation and leaves old ready usable

**Priority: important; fix before live execution.**

- **Location:** `src/workflow.mjs:61` spreads `input.sources` before its schema is checked at line 119. The uncaught exception skips the `input_incomplete` path at line 136 and the pending-block recording at line 97. The next no-input event reaches lines 156–161.
- **Reproduction:** accept a valid ready seed; use the normal follow-up fixture to prepare a fresh T002 `user_change`, then replace only `sources` with `{ malformed: true }`; invoke `process`; after its rejection, use `getState()` to prepare a valid T003 `no_new_input` with the original sources and current accepted state.
- **Observed:** T002 rejects with `TypeError: (input.sources ?? []) is not iterable`, rather than returning an input-check/control result. `pending_block` remains null. T003 returns `kind=reuse`, `workflow_state=active`, and `handoff.eligible=true`, with the old completion/handoff display. Adapter invocations remain one. The malformed turn creates no input-check or held-state record. By comparison, `sources=null`, a string, or `[null]` with a non-control runtime reaches the normal failed-input path and makes no call.
- **Impact:** a malformed contract input with a known request ID bypasses the persisted failure state, allowing the previous goal to appear currently ready after an unassessed change attempt. This is the same lifecycle risk addressed by the prior spec correction, through an earlier input-shape path.
- **Required correction:** make the pre-validation control observation path safe for invalid input fields, then preserve the normal failed-input notice/pending state. Continue to honor a valid independently observed pause/cancel even when the ordinary input is malformed. Do not infer a new goal from the invalid payload or repair the payload silently.
- **Regression expectation:** malformed source-container/entry shapes do not throw before the validation result is recorded, make no model/delivery call, and cannot restore old handoff on the next no-input event. Current pause/cancel priority remains intact.

## Q3 — A failed model output is displayed next to an unqualified passed label

**Priority: moderate display correction.**

- **Location:** `src/workflow.mjs:92–99` passes the separately valid `control_notice` report to the display; `src/display.mjs:44–46` labels every report simply `자동 검사`.
- **Reproduction:** run the normal initial input with a synthetic adapter returning `not-json`, or a missing/unavailable validator.
- **Observed for invalid JSON:** `modelReport.automatic.status=failed`, `report.profile=control_notice`, and `report.automatic.status=passed`. The returned display is:

```text
검사 실패로 새 결과의 채택과 전달을 차단했습니다.
재개 조건: 검사 사유를 확인한 뒤 별도 유효 회차를 준비
자동 검사: passed
자동 검사 범위만 확인했고 의미 정확성은 별도 검토하지 않았습니다.
```

- **Impact:** the valid notice-format check is not identified as such. The generic passed label can be read as the F01 output's validation result, despite that output having failed. Machine gates remain closed; the problem is the report/display distinction required by V16 and README §8.3–8.4. The parent first flagged this ambiguity and this reviewer independently reproduced it.
- **Required correction:** label the control-notice check separately, and show the failed/unavailable model-output check when that observation exists. A simple deterministic label/status correction is sufficient; no new UI or semantic-review feature is needed. Retain the distinction on no-input reuse of the unresolved failure.

## Fresh verification and evidence boundaries

Executed from the N02 directory:

```powershell
node --test tests/core-contract.test.mjs tests/core-workflow.test.mjs
```

Observed: exit 0; **57 tests, 57 passed, 0 failed**. The suite uses the real `ArtifactStore` and default validator, including byte-exact file hashes, append-only records, state-copy isolation, known malformed semantic failure blocking, unique logged question IDs, and the corrected pending-goal/no-input branches. Test pass counts are not assertion counts or a substitute for review.

Q1–Q3 were additionally reproduced through inline Node ESM scripts using the real workflow/default validator, existing fixture constructors, synthetic in-process adapters/runtime observations, and a byte-preserving in-memory implementation of the documented artifact-store interface. These probes wrote no source or test files and made no external calls. Q1 and Q2 observations concern control/state flow rather than disk persistence. The existing real-store tests independently cover the actual SHA-256 byte bindings.

The review also inspected the separation of original input/output bytes, supplied checker observations, normalized semantic status, acceptance records, usage observations, and delivery/handoff gates. The corrected known-failure normalization recognizes a failed status/finding before filtering malformed finding fields; failed/unavailable automatic checks remain non-adoptable. All logged question IDs, including not-sent IDs, remain reserved. An unchanged accepted ready can recover from a runtime-only restriction, while an unresolved pending change/failure remains held in the covered paths. Q2 identifies an earlier exception path outside that latter coverage.

The following are documented scope limits, not additional blocking findings: state is maintained per workflow instance without durable restart/replay; delivery confirmation is for a whole batch and external cancellation behavior belongs to the sink; actual runtime truth/provenance belongs to the trusted host provider; injected validators are trusted implementations; and natural-language meaning is not established by structural Ref/ID checks. No platform, production-security, NLP, or N03 features are added to this review's acceptance conditions.

Initial reviewed SHA-256 values:

| File | SHA-256 |
|---|---|
| `src/artifacts.mjs` | `fe1239e42b50f8ef106d4c3ff7a7ffc1121d93bcd0937a1b97567c5c1599eeb1` |
| `src/contract.mjs` | `727f258b8158c749bb86d557a472d471bbce596b2eea148aba13bca5512430f1` |
| `src/display.mjs` | `6dc1357d37b04b8bf30d2c4eef29b9287c3d42deb989c40b5a2e0dbcd8aca30b` |
| `src/workflow.mjs` | `b20179968134a0694c6785b30678d3f3e2fc64c0227eb3887925de67954918e9` |
| `tests/core-contract.test.mjs` | `cdf3d316bf990de6c840c6dc5653d2960e4fec34146970bd98e63d025be627a2` |
| `tests/core-workflow.test.mjs` | `d55d36b17dd81a34acc92a0198d517e581eb601ea7f7677ebb09847c2bc7f627` |

At the initial checkpoint, the final scoped quality verdict was pending until corrections and their focused/full verification were independently reviewed. The original observations and initial line references above remain as history; the correction review below supersedes that pending status.

## Correction review and final verification

The implementation owner applied narrow corrections and added six named regression tests. This reviewer reread the changed control/source handling, display, API documentation and tests, then independently reran the complete core command shown above. Observed: **exit 0; 63 tests, 63 passed, 0 failed, 0 cancelled, 0 skipped**.

| Finding | Inspected correction in final snapshot | Independently observed result |
|---|---|---|
| Q1 | `workflow.mjs:52–71` records source first-observation order and checks that resume evidence is unconsumed and newer than the latest pause; lines 158–159 permit latch release only after input validation and that evidence check; line 173 suppresses consumed/stale resume calls; lines 287–292 order explicit controls. | The original ready → pause1 → consumed RESUME1 → pause2 → replay sequence remains `user_paused`, handoff false, and two total calls. A fresh RESUME2 then succeeds. Repeating that consumed resume without another pause adds no call. A resume first blocked by budget is usable after the budget clears, but a later pause invalidates that pending evidence. |
| Q2 | `workflow.mjs:81` safely handles non-array input/observed source containers. `contract.mjs:82–90` validates candidate control-source/ref shapes before using them; line 161 validates supplied `control_sources`. Invalid ordinary input still reaches the recorded input-failure path. | The original malformed `sources={malformed:true}` turn returns a failed input check and `input_incomplete` notice without throwing. The subsequent valid no-input event remains held, handoff false, with no restored ready display and no extra call. The full suite additionally confirms malformed entries/observed sources and valid independently observed pause/cancel priority. |
| Q3 | `workflow.mjs:123–126` retains the actual model-check status for unresolved notices and passes the current model report to rendering. `display.mjs:45–50` distinguishes notice-format and F01-output checks and avoids implying F01 checks completed merely because the notice is valid. | Both `failed` and `unavailable` model-output paths display `상태 안내 형식 검사: passed` separately from their actual `F01 출력 자동 검사` status. The same distinction remains on later no-input reuse; no unqualified `자동 검사: passed` line remains in those displays, and handoff stays false. |

Six independent inline synthetic branches were run with assertions: the original Q1 replay plus new/consumed resume continuation; pending resume after budget clearance; pending resume superseded by a later pause; the original Q2 malformed-input/no-input continuation; Q3 failed-output immediate/reused display; and Q3 unavailable-checker immediate/reused display. Every branch completed with exit 0. They used the same independent byte-preserving in-memory store approach as the initial probes and no external calls. The fresh complete suite also exercised the real on-disk `ArtifactStore`, original-byte/report hashes, S1–S3 spec regressions, in-flight pause/cancel handling, valid ready preservation under runtime limits, logged question uniqueness, and dependent multi-turn decisions.

The implementation owner's supporting evidence was inspected: `core-red-quality-01.log` records the six initial failing regression tests; focused `core-green-quality-q1.log`, `core-green-quality-q2.log` and `core-green-quality-q3.log` record 5/5, 2/2 and 1/1 passing selected tests respectively; `core-quality-fixed-verification.log` records the owner's full 63/63 run. Those logs support the change history; the final verdict also relies on this reviewer's fresh execution and independent probes rather than treating an owner's green log as sufficient.

Final file hashes were recalculated and agree with the corresponding entries in `records/core-implementation-manifest-v03.json`:

| File | SHA-256 |
|---|---|
| `src/artifacts.mjs` | `fe1239e42b50f8ef106d4c3ff7a7ffc1121d93bcd0937a1b97567c5c1599eeb1` |
| `src/contract.mjs` | `f9e7b8ebe2c4f6bdb25055ae7bf04b9e19cfcd7519b861fdbbacfb5f9ffa5e36` |
| `src/display.mjs` | `acc8e9259d7b8551fca114697a03d3690aa30e83da245a4205bac21a2b725f01` |
| `src/workflow.mjs` | `51f94e57543e5485fa29d6e99f707f423ed1969834d8c64e6a263fe1c1bd55cb` |
| `tests/core-contract.test.mjs` | `cdf3d316bf990de6c840c6dc5653d2960e4fec34146970bd98e63d025be627a2` |
| `tests/core-workflow.test.mjs` | `d1e5692261aed8caf0e77a51a35c843ee0196c7554fea3ce11107e2c7471b062` |
| `docs/core-api.md` | `81ed79a3e9f2e7d013795d54dd27fe0a53808b379cacd988e2a580d2685b5cce` |
| `docs/core-coverage.md` | `c34a5df1d62d9b3da90d0b6c0377962718c583d6115f638bed14c61da001e170` |

The previously documented trust and scope limits remain. This review did not add durable replay, partial delivery, natural-language control detection, formal model-quality evaluation or production hardening requirements. Only this review document was edited by the reviewer during both review passes; implementation and regression-test corrections belong to the core implementer.
