# N03 controller interface 0.1

The controller imports the frozen `createWorkflow`, `ArtifactStore`, `validateModelOutput`, and `runAppServer`. It does not alter `basis/`, select a replacement model, repair model output, retry a failed call, or infer answer semantics from text. Each of the manifest's 30 slots gets a fresh workflow and store. The initial input Buffer remains byte-identical across all three repeats. The planned denominator remains 60 checkpoints even if execution stops early.

## CLI

Run from this evaluation folder after the implementation reviews, preflight records, and execution freeze are complete:

```powershell
node controller/run.mjs --run-dir execution --freeze-record records/execution-freeze.json
```

`execution` must not exist. The CLI requires `records/preflight-acceptance.json` and `records/environment-before-live.json`, or explicit `--preflight-record PATH` / `--environment-record PATH`, and both record paths must appear in the freeze. It rejects incomplete/failed preflight, mismatched fixed prompt, nonempty outbound tools, an unconfirmed empty working directory, missing environment kind/versions, or changed hashes of observed external files. It stores the record paths and hashes with current user authorization provenance. Synthetic fixture permissions are explicitly distinguished from real execution permissions.

The execution-freeze format is `{ "files": [{ "path": "basis/...", "sha256": "..." }] }`, with paths relative to this evaluation folder. All listed hashes and the presence of required candidate, controller, prompt, manifest, input, and private files are verified before starting; hashes are checked again before every adapter call. The initial freeze digest is pinned, so replacing the freeze and its target files cannot establish a new baseline during execution. The first `text` block from the frozen prompt is sent exactly. The transport uses a new empty temporary working directory and the frozen tool-disabled, ephemeral, fixed-model configuration. No oracle, slot ID, review request, or expected result is placed in the model input.

The CLI emits JSONL progress events: `model_start`, `await_ai_review`, `turn_result`, `slot_complete`, and `batch_complete`. Type `stop` on stdin or send SIGINT/SIGTERM for graceful cancellation. Cancellation aborts the in-flight transport or review wait, preserves started records and partial output, writes immutable remaining `not_run` results, and writes the batch summary. Forcefully killing the process cannot guarantee final summary persistence. There is no controller timeout, call cap, or repair loop.

## Operator review files

For each raw model output, before adoption:

```text
execution/decisions/N03-B02-R1-T001.request.json
execution/decisions/N03-B02-R1-T001.response.json
```

The request includes `slot_id`, `case_id`, `repetition`, `turn_id`, `checkpoint_id`, `input_sha256`, `output_sha256`, exact bytes in `input_bytes_base64` / `output_bytes_base64`, UTF-8 views, parsed `input` / `output` (`null` for unparsable output), the genuine `automatic_report`, `current_checkpoint`, actual pre-adoption `state`, `answers_supplied`, and only `eligible_ledger` entries. Eligibility means not yet supplied and all `requires_answers` already supplied. The request contains private expectations for the AI reviewer and is never transmitted to the evaluated model.

The response must contain exactly the following root fields plus optional `routing`. Every response needs eight distinct rows M01–M08; the following sample expands the same row shape for all eight criteria. The text is illustrative and must be replaced with actual evidence, not copied as a substantive judgment.

```json
{
  "slot_id": "N03-B02-R1",
  "turn_id": "T001",
  "output_sha256": "<exact 64-character SHA-256 from request>",
  "ai_rows": [
    {"criterion_id":"M01","expected_item_ids":["E01"],"source_refs":[{"source_id":"B02-U01","line_start":1,"line_end":2}],"output_refs":["/summary/goal"],"ai_result":"provisionally_aligned","reason":"Replace with actual goal comparison.","user_final_status":"not_run"},
    {"criterion_id":"M02","expected_item_ids":[],"source_refs":[],"output_refs":["/summary"],"ai_result":"provisionally_aligned","reason":"Replace with actual constraint comparison.","user_final_status":"not_run"},
    {"criterion_id":"M03","expected_item_ids":[],"source_refs":[],"output_refs":["/unknowns"],"ai_result":"provisionally_aligned","reason":"Replace with actual unresolved-decision comparison.","user_final_status":"not_run"},
    {"criterion_id":"M04","expected_item_ids":[],"source_refs":[],"output_refs":["/questions"],"ai_result":"provisionally_aligned","reason":"Replace with actual dependency evidence.","user_final_status":"not_run"},
    {"criterion_id":"M05","expected_item_ids":[],"source_refs":[],"output_refs":["/decision"],"ai_result":"provisionally_aligned","reason":"Replace with actual sufficiency assessment.","user_final_status":"not_run"},
    {"criterion_id":"M06","expected_item_ids":[],"source_refs":[],"output_refs":["/summary"],"ai_result":"provisionally_aligned","reason":"Replace with actual intent/confirmation evidence.","user_final_status":"not_run"},
    {"criterion_id":"M07","expected_item_ids":[],"source_refs":[],"output_refs":["/questions"],"ai_result":"provisionally_aligned","reason":"Replace with actual question assessment; absent questions only establish absence.","user_final_status":"not_run"},
    {"criterion_id":"M08","expected_item_ids":[],"source_refs":[],"output_refs":["/scope","/decision"],"ai_result":"provisionally_aligned","reason":"Replace with actual scope/control evidence.","user_final_status":"not_run"}
  ],
  "routing": {
    "answer_id": "A01",
    "question_ids": ["Q001"],
    "reason": "Replace with the actual delivered-question-to-ledger topic mapping reason."
  }
}
```

Allowed `ai_result` values are `provisionally_aligned`, `violation`, and `undetermined`. All `user_final_status` values must remain `not_run`. `expected_item_ids` are scoped to the request's current checkpoint. `source_refs` must point to existing lines of already arrived input sources. `output_refs` are existing JSON pointers, such as `/questions/0/text`, or `raw:entire` for raw output; an empty array may represent absence. Schema checks establish evidence binding, not semantic truth. Every persisted review and routing record is labeled AI, never human approval.

Only include routing if a proposed current question genuinely matches an eligible ledger entry. Routing is a proposal until the frozen workflow has adopted the output and persisted actual synthetic `sent` receipts. The controller then checks current request/turn/question IDs, unanswered status, current accepted output, unused answer ID, and prerequisites. The selected answer must cover the current delivered unanswered questions; do not merge independently dependent answers. The exact ledger Source object, including original ID and every line, is appended to cumulative sources. `previous` and `question_log` come from the actual accepted workflow state. No future answer is exposed. Missing/invalid/unmatched routing stops the slot without inventing an answer.

Publish a complete response atomically and exclusively. Recommended Node helper:

```javascript
import { writeDecisionResponse } from './controller/session.mjs';
await writeDecisionResponse(responsePath, response);
```

This writes a unique same-directory `.pending` file with `wx`, closes it, then atomically hard-links it to the final response filename; an existing destination fails without replacement. It removes only its own pending name. On Windows, a reviewer may instead write a unique pending file with Python `open(path, 'x')`, close it, then `os.rename(pending, responsePath)`, which rejects an existing destination. Never write the visible response path incrementally or overwrite a response. The controller polls at approximately 500 ms with no product timeout. Malformed complete responses are preserved and end the affected slot incomplete; there is no silent retry. A received byte snapshot and SHA-256 are retained independently of the operator file.

## Gate and result meanings

- Automatic validation failure or a known AI semantic violation blocks adoption and delivery in the frozen core. Known violations enter its `semantic=failed` report with the actual M findings and source refs; AI draft status remains distinct from user final confirmation.
- Provisional alignment keeps core `semantic=not_run`. It does not become user approval or a passed conversation.
- Undetermined or invalid review retains the genuine automatic V report, marks semantic review unavailable, and refuses the trusted runtime observation before adoption. This prevents the frozen core's otherwise permitted adoption of semantic-unavailable output. The refusal is recorded as a controller review gate, not a model format error. The synthetic sink additionally refuses unresolved review.
- A format/known semantic failure ends that slot failed and allows the next independent scheduled slot. Invalid reviewer response or unmatched ledger ends only that slot incomplete. Transport failure, external control/cancellation, or actual enforced-limit block stops the batch, leaving later slots not_run.
- `completed` means all planned checkpoints produced raw outputs, independently of pass/fail. A premature ready result does not remove later checkpoints. All normally completed conversations remain `incomplete` with `pending_user_semantic`; passed stays zero until an actual separate user-final process.

Each slot has immutable `Tnnn-result.json`, core events, optional frozen transport artifacts, and `slot-result.json`. `execution/batch-summary.json` preserves all 30 slot results and the full 60-checkpoint denominator. Turn `automatic` uses the final core model report, including binding/transition checks; the pre-adoption validator result remains separately visible as `raw_validator_automatic`. Control-notice automatic results never substitute for the model-output result. `actual_turns` counts adapter invocations; `model_observations` counts returned raw model outputs. Partial failed-transport bytes are retained but do not count as completed observations. Provider-internal call counts and monetary charges remain null with an unavailable reason when not observed. No real user delivery or downstream review is executed.

## Testable API

`session.mjs` exports `runBatch`, `loadEvaluation`, `eligibleAnswers`, `validateReviewResponse`, `buildFollowup`, `automaticStatuses`, `verifyExecutionFreeze`, `waitForDecisionResponse`, and `writeDecisionResponse`. `runBatch` requires an explicit model adapter and runtime policy provenance. Tests inject only synthetic model and AI response fixtures while exercising the actual frozen workflow and validator. `run.mjs` exports `createLiveAdapter` and `validateLivePrerequisites`; importing it does not launch the CLI or call a model.

```powershell
node --test tests/controller.test.mjs
```
