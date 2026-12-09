# Core verification boundary and fixture mapping

2026-11-26. Basis: F01-CONTRACT-0.3, execution-policy.json, N01-EVAL-0.2 control-and-fault cases. This records automatic development checks, not independent model quality, user semantic approval, or formal G1/G2/R01–R03 success.

The core has 63 named Node tests at this checkpoint. A test can contain multiple branches and assertions. The N01 specification has 14 control groups and 13 fault groups; these are 27 fixture groups, not 27 assertions. E01–E04 are overlapping categories and are not added as extra executions.

| Fixture | Implemented branch evidence in core tests |
|---|---|
| C01 | Actual accepted clarifying output, synthetic sent records, effective waiting, no new answer: no extra call/revision/delivery |
| C02 | Both ready and clarifying seeds; immediate pause, document-only change retains pause, direct resume rechecks exhausted budget, later allowed resume can call; new pause during resumed call remains latched |
| C03 | Accepted version then cancel; same-ID resume blocked; a new request ID starts with fresh initial state |
| C04 | Both initial enforced/exhausted block and later exhausted accepted open-blocking conversation; no false ready |
| C05 | Ready retained in separate later budget-exhausted and next_review=false branches |
| C06 | Explicit enforced/unconfigured, actual synthetic mandatory-limit flag, null policy ID; no record-only substitution |
| C07 | Explicit enforced/required_cap_unobservable with mandatory synthetic policy record; no substitute limit |
| C08 | Missing previous state/base revision and missing input state block before adapter |
| C09 | 12,000 code points/5 documents allowed; 12,001/5 and 12,000/6 blocked; Unicode astral character, CRLF normalization and duplicate original ID measured separately |
| C10 | clarify=false blocks model before any question generation/transmission |
| C11 | Sink not_sent, missing confirmation, and exception keep accepted clarifying understanding without waiting |
| C12 | Pause after validator but before adoption/transmission prevents sink call and waiting |
| C13 | Explicit record_only/not_applicable permits ready/handoff; unknown usage is null with reason |
| C14 | Syntactically valid record_only input cannot override trusted mandatory_limits=true; V12 failed before call |
| F01 | Closing brace removed from exact synthetic seed bytes: V01, raw bytes retained |
| F02 | completion removed: V01, no adoption/transmission |
| F03 | Absent Source Ref: V02, no adoption/transmission |
| F04 | Bound checker report with injected V02 failure blocks; inconsistent failed/unavailable headline cannot be promoted to passed |
| F05 | Checker returns no report: unavailable, no adoption |
| F06 | Checker throws: unavailable, no claim that checks completed |
| F07 | Injected adapter error without output is a separate execution_failure, not a new notice reason |
| F08 | Injected already-observed ETIMEDOUT without output is a separate execution_failure; no new numeric timeout was invented |
| F09 | Cancel during in-flight adapter, then late valid and malformed outputs; exact late raw bytes preserved without adoption; cancellation stays the observed control |
| F10 | Real report computed for another serialized output has a different actual SHA-256; workflow rejects V14 mismatch |
| F11 | Previous accepted open blocking unknown omitted without evidence: V05 rejects; previous state remains unchanged |
| F12 | ready with ask_user action: V11 rejects |
| F13 | Four single budget defects: omitted mode, record_only/available, record_only with nonnull policy, enforced/not_applicable. Each blocks via V01 without mode default |

Additional checks cover every schema level, unexpected/inherited-name keys, required six completion IDs, direct-user confirmation source kind, critical proposals, real revision/delivery binding, resolved/reclassified unknown evidence, changed critical summary evidence, dependency cycles/prerequisites, question repeat reason, control provenance, immutable source lines, byte-exact model/control reports, deterministic display, append-only files, concurrency, input copies, known semantic failures, the last allowed ready call and four dependent decisions requiring five legitimate adapter calls.

Automatic limits:

| Rules | What is checked | What is not established automatically |
|---|---|---|
| V01–V03 | Exact keys/types/enums, identities, refs/ID targets, direct-user source kinds, critical proposal links | Natural-language faithfulness or whether a confirmation really answers the proposal |
| V04–V05 | Actual in-instance accepted state/delivery, preserved source text, prior open items, structural reclassification and critical summary change notes/new refs | Semantic equivalence of changed wording; a structurally unchanged ID can still be misinterpreted |
| V06–V11 | Six completions, ready invariants, dependencies, actual sent waiting, legal state/action/reason combinations, recorded hold/control support | Whether an omitted unknown should exist, whether question options are neutral, true support scope, actual natural-language justification |
| V12–V15 | Separate runtime observation, mandatory limits, pre/post gates, current-instance record binding, real byte hashes, confirmed sink outcome, adoption/handoff suppression | Truth of a dishonest host provider/checker/sink, service-side events not exposed by an adapter, semantic accuracy |
| V16 | Pure deterministic rendering from accepted fields, fixed status text, explicit semantic status; failed drafts excluded | Human interpretation, visual UI behavior outside the returned plain text |

M01–M08 remain separate review tasks. These tests use synthetic source material and in-process model/sink adapters. They are not model-generated accomplishments, real user responses, user deliveries or independent evaluation data. Parent-owned live runs must preserve their own raw outputs and metadata without modifying them into test fixtures.

Red/green evidence:

- core-red-01.log: initial 39-test run, 38 expected feature-absent assertions failed and the fixture-count metadata test passed.
- core-green-attempt-01.log: the initial 39 tests passed.
- core-red-02.log: 47 tests, seven focused regressions failed. Root causes were inherited-key schema acceptance, untracked unknown structural changes, inconsistent checker status promotion, validation overriding cancellation priority, empty/reused input calls, control-event hash calculated after mutation, and controls lacking immediate notice.
- core-green-02.log: all 47 passed after isolated fixes.
- core-red-03.log: later pause during a resumed call was incorrectly cleared by reprocessing the old resume event.
- core-green-03.log: focused regression passed after limiting resume to the initial event/control generation.
- core-green-04.log: all 50 tests passed, including the accepted-blocking budget branch and five-call dependent-decision path.
- core-red-04.log / core-green-05.log: the failed-transport observation regression first showed observed tokens being discarded, then passed after preserving explicit Error.transport/Error.usage/Error.outputBytes with execution-failure linkage.
- core-red-spec-01/02/03.log: independent review reproductions found stale ready reuse after a changed-goal validation/transport failure, malformed semantic failure being downgraded, and reuse of a not_sent question ID. Additional regressions separate pending changed goals from resolved runtime-only blocks.
- core-green-spec-01.log and core-spec-fixed-verification.log: the independent review fixes pass; the latter is the fresh full 57-test run. The prior empty-reply/repeated-old-source expectation now remains held instead of returning to waiting, because no new valid step resolved its input failure.
- core-red-quality-01.log: six independent quality regression tests first failed, reproducing consumed/stale resume evidence, malformed input/control-source containers escaping normal validation, and unqualified passed notice labels.
- core-green-quality-q1/q2/q3.log: focused fixes passed. Resume tests include replay after a newer pause, replay with no active pause, genuinely pending evidence held by budget, pending evidence superseded by another pause, and a pre-pause source relabeled as resume. Input tests cover object/null/string containers, null/malformed entries, malformed trusted control_sources, and independent pause/cancel priority. Display tests cover both failed/unavailable model checks and their later unresolved-failure reuse.
- core-quality-fixed-verification.log: the fresh full 63-test run passed after Q1–Q3 corrections. The C02 fixture now adds a new direct-user resume Source instead of changing a previously supplied document's kind; its original document remains unchanged.

Tests added solely to verify already-existing behavior (for example source immutability and the five-call path) passed on their first run; they are additional verification, not claimed separate red/green implementations. No test counts are represented as assertion counts.
