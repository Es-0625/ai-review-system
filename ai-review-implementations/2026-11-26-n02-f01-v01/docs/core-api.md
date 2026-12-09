# N02 F01 core API

2026-11-26 · Node.js v24.18.0 built-ins only. Scope: the single F01 contract, validation, adoption, delivery evidence and append-only artifacts. No installed dependencies, model implementation, UI, external lookup, retry scheduler or numeric runtime caps are included.

```js
import { ArtifactStore } from '../src/artifacts.mjs';
import { createWorkflow } from '../src/workflow.mjs';

const store = new ArtifactStore(uniqueRunDirectory);
const workflow = createWorkflow({
  store,
  model: async ({ inputBytes, input, signal }) => ({
    outputBytes: exactRawResponseBuffer,
    usage: { input_tokens: observedInputTokens },
    transport: { kind: 'external_model_adapter', actual_model_calls: 1 }
  }),
  runtimeProvider: async ({ requestId, turnId, phase, state }) => ({
    runtime: actualCurrentRuntime,
    record_ref: actualRuntimeRecordPath,
    mandatory_limits: false
  }),
  deliverySink: async ({ requestId, turnId, questions, input, output, signal }) => ({
    status: 'sent',
    kind: 'synthetic_test_sink',
    detail: 'Collected by the synthetic development harness; no actual user delivery.'
  })
});

const result = await workflow.process(exactInputBuffer, { eventId: 'actual-event-id' });
const state = workflow.getState(requestId);
```

The identifiers and values in this example are integration placeholders, not user facts or observed usage. Input and output must satisfy the exact copied F01-CONTRACT-0.3 schemas. `process` preserves the original input bytes before validation; the model receives separate copies of both the parsed input and bytes. The model cannot receive expected checkpoints or future answer ledgers through this API unless the caller incorrectly inserts them into the contract input.

`runtimeProvider` is a host capability outside the model-visible input. It is called at `before_call`, `before_adoption`, and, for questions, `before_delivery`. Supply the independently observed runtime and its real record reference every time. The core records each returned snapshot in its own artifact directory. A supplied input's `runtime` is never itself taken as this independent observation. `mandatory_limits` is a required boolean; `record_only` cannot bypass `true`. `budget.mode` is required in the input. No mode or limit is inferred.

The runtime object has only the contract's control/control_refs/authorization/budget/input_status fields. Trusted control refs must point to direct user_message source lines. A snapshot may additionally supply `control_sources` outside runtime when a newly arrived control source is absent from the model input; these use the same exact Source schema. Malformed source containers/entries are retained in the raw input/observation and lead to an input_incomplete record instead of an exception before validation. A valid independently observed pause/cancel still has priority when ordinary input is malformed. The host is responsible for the actual meaning and provenance of these observations. The core validates types, direct-user source kinds and record binding; it does not recognize Korean or other natural-language commands.

`model` returns `{outputBytes, usage?, transport?}`. `outputBytes` must be a Buffer, Uint8Array or string. Original bytes, including whitespace and invalid JSON, are preserved. Usage keys are `input_tokens`, `output_tokens`, `cached_input_tokens`, `total_tokens`, `cost_usd`; unobserved values are null with `unavailable_reasons`, never estimated as zero. `actual_model_calls` comes only from adapter metadata; adapter invocations are counted separately. An error or missing output is an `execution_failure`, not an invented control_notice reason or JSON failure. The core has no technical/model retry and imposes no timeout. A transport can report its already-observed timeout by throwing an error with its code.

A thrown Error may carry `.transport`, `.usage` and `.outputBytes`. Observed failed-turn usage and adapter metadata are preserved exactly as on success; any partial output bytes are preserved separately without attempting model validation. `executionFailure.transport_record_ref` links the persisted adapter observation, whose metadata can contain the upstream record_ref. A transport that exposes an error `.record` must normalize it to these explicit properties before throwing; the core does not infer usage from arbitrary adapter-specific objects.

`deliverySink` confirms the entire question batch. It returns `status: sent|not_sent`, `kind: synthetic_test_sink|user_delivery`, optional detail and record_ref. Actual `user_delivery` requires an upstream record_ref. The core always adds its own per-question record with `actual_user_delivery`. A missing/unknown/throwing sink is not confirmed. Partial batch delivery and retry are not implemented; a sink that needs partial outcomes must not claim whole-batch `sent`. A real sink must honor AbortSignal and arrange its external action/confirmation so cancellation does not start additional transmissions.

`getState` returns a deep copy. Follow-up input must use its revision, accepted_output, effective_status and question_log. Answer refs may be appended only for logged questions connected through the current event.reply_to to actual new direct-user source lines. Sources preserve their original ID, kind, synthetic flag and line text. Prior accepted outputs or sent claims from input alone cannot establish state. All previously logged question IDs remain reserved, including not_sent IDs; delivery retry is not implemented.

The state also carries pending_block and pending_change outside the model contract. A failed changed-goal assessment cannot revive the older ready handoff merely because the next event has no input. Validation/input/delivery blocks remain explicit notices; a prior transport failure is returned as execution_failure with reused_failure=true and no new adapter invocation. A change blocked before assessment remains held with report=null when a runtime-only gate clears; it still needs a valid new assessment. A runtime-only block without any changed input can clear when a new actual runtime observation resolves that block. Successful adoption clears the pending assessment state.

```js
const result = await workflow.control(requestId, {
  control: 'pause', // or 'cancel'
  eventId: 'actual-control-event-id',
  sources: [directUserControlSource],
  refs: [{ source_id: directUserControlSource.id, line_start: 1, line_end: 1 }]
});
```

`control` sets the latch synchronously, signals any current adapter, and immediately records/returns a valid control_notice. Pause is released only by a later direct-user `event.kind=resume` with fresh source evidence. The core records when a source line was first observed, the event kind, and the latest pause's event sequence. Resume evidence must first appear in a resume event after the latest pause and must not already have been consumed by a model invocation. An unconsumed pending resume may be reused after a budget/authorization gate clears, as long as no later pause superseded it. Replaying a consumed resume cannot release a newer pause or start another call even without an active pause. A new pause that arrives during a resumed call is retained. Cancellation cannot be undone under the same request ID. Late raw output is preserved but cannot be adopted. Concurrent `process` calls for the same request are rejected; different requests may proceed independently.

Return variants:

| kind | Returned material |
|---|---|
| model_output | output, report, usage, state, deterministic display, artifact references |
| control_notice | notice and its own report; if a model was attempted, modelReport holds its separate validation/adoption result; inputReport, usage and raw artifacts remain available |
| reuse | Existing accepted state/report with a new reuse event; no model invocation. An unassessed pending change returns report=null and explicit handoff=false instead of inheriting old ready |
| execution_failure | executionFailure and usage; report=null; no fabricated control notice |
| input_failure | Invalid JSON/missing request ID input bytes and inputReport; no model invocation |

A ready result may be adopted on the last allowed call while a later runtime restriction prevents handoff. In that case the result is control_notice with `modelReport.adoption.accepted=true`, `state.accepted_output.decision.status=ready_for_review`, and handoff false. The control notice itself always has adoption=false and does not redefine the six completion conditions.

Display labels name the checked object: `상태 안내 형식 검사` for control_notice and `F01 출력 자동 검사` for a model-output report. When an output failed or its checker was unavailable, that actual model check status is shown separately beside the notice's own format status. Pending failure state retains this distinction on later no-input events; a valid notice-format result is never labeled as a passed F01 output.

`validateModelOutput({inputBytes, outputBytes, runtimeSnapshot, state})` is the default real validator. Its pure-contract report marks V13/V15/V16 not_applicable because those observations belong to the connector. The workflow replaces those with its observed outcomes, binds V14 to actual persisted bytes, and refuses missing/mismatched/inconsistent reports. Injected validators are trusted checker implementations; the core cannot prove that an arbitrary supplied function honestly performed its checks. Injection is used to test failed/missing/unavailable checker paths.

`process(..., {semantic})` accepts a separate trusted review record and preserves the raw supplied observation. Default is not_run. Known failed blocks adoption even if its finding fields are malformed; malformed evidence cannot erase a known failure. An asserted passed record requires all M01–M08 passed once and a reviewer; the core does not itself perform that natural-language review or invent user confirmation. Unavailable/not_run remain explicitly visible and cannot establish evaluation accuracy or consistency.

State is maintained within the workflow instance; records remain on disk. Automatic restart/replay or importing an accepted state is not implemented. Use a fresh unique directory and instance for each independent trial, and retain the same instance throughout its conversation. Do not create another workflow against an existing conversation directory and call it a resumed conversation. Durable replay and multi-process operation are outside N02's minimal core.

Run the core checks from the N02 directory:

```powershell
node --test tests/core-contract.test.mjs tests/core-workflow.test.mjs
```

These tests inject synthetic adapters and sinks and make no external model calls. Parent-owned transport and live-development records are separate.
