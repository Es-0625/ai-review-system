# D07 common meaning policy v01

This directory is an isolated, schema-compatible policy implementation. No original prompt, report, assessment, approval, failed run, or source pair was edited. No model/transport was invoked, no GitHub write was made, and no commit was created.

The output remains `MeaningOutputV03` / `N05-M07-ASSESSMENT-0.2`. Schema changes are descriptions only. The policy distinguishes the source-required purpose/conditions from the proposal actually observed. A permitted method is not automatically the sole required method; a clear shared source objective may be `evidence_or_condition` or `other` with an explanation when no unique method is specified. The validator never copies `observed_target` into `requirement.target`.

`workflow_observation` mainly observes human adoption, change, hold decisions, utility or burden. `paper_trace` mainly applies specified rules/criteria to inputs to inspect logic or expected judgments. Paper, screen, a hypothetical example, or manual work does not decide the category. For mixed actions, the main question, observations and decision-changing conditions determine the supported primary target; genuine ambiguity remains `unclear`/`undetermined`. This is semantic guidance, not a keyword classifier.

## Focused identical-pair evaluation API

Import the evaluator API from `index.mjs`. It deliberately does not import or re-export the approval checker.

```js
import {
  POLICY_VERSION, commonInstructions, outputSchema,
  prepareMeaningRequest, validateMeaningResponse,
} from './d07-meaning-policy-v01/index.mjs';
import {checkScopedExpectations} from './d07-meaning-policy-v01/checker.mjs';

// inputBytes/outputBytes are the unchanged original byte buffers.
const request = prepareMeaningRequest({
  arm: 'candidate', // or 'baseline'
  inputBytes,
  outputBytes,
});
// request = {payload, inputBytes, input_sha256, system, outputSchema, policy_version}
// request.inputBytes are the newly prepared judge-input bytes, not original inputBytes.
// Send only request.inputBytes/system/outputSchema through the owned receipt-bound
// transport after the runner's authorization, current-control and preflight checks.

const structural = validateMeaningResponse({
  arm: 'candidate', inputBytes, outputBytes, response: parsedJudgeOutput,
});
// {status, errors, reason, derived_m07_status, policy_version,
//  natural_language_truth_verified_automatically:false,
//  user_final:'not_run', approval_expanded:false}

const comparison = checkScopedExpectations({
  slot_id: originalSlotId, arm: 'candidate', inputBytes, outputBytes,
  response: parsedJudgeOutput,
});
// comparison is checker-side only; never add it to the judge request or prompt.
```

The shared evaluator requires a real baseline `status=review`. It reuses the frozen `wholeflow-baseline-meaning-proposal-v02/contract.mjs` `reviewProjection`: only source-map shape and derived mode are projected. The request also retains the original, identity-blinded `baseline_context.baseline_input`, including `operating_context` and `prior_turns`. No F01, accepted request, upstream approval or handoff is invented. All baseline M07 output refs are checked against the actual original output as well as the projection; `/mode` cannot become evidence.

Candidate payloads preserve the actual source/F01 data and response, omitting the prior identity/hash blinding fields. Additional API keys such as `oracle`, `developmentExpectations` or approval data are rejected. Existing input/output schemas reject added non-schema metadata at any depth. Original source prose and legitimate condition fields are preserved; there is no keyword removal or rejection of source text. The focused API fully checks input/output shapes and exact pair binding. It does not replace the candidate's full report validator, owned transport, execution permission, current-control checks, receipt checks, or the runner's artifact freeze.

Further exports:

```js
prepareMeaningPayload({input, output});
// Pure validated-schema blinding helper for a full candidate pair or the precise
// source-map/mode-only baseline projection. Does not bind original byte hashes.

validateM07Policy({input, output, assessment, verdicts});
// Existing V03 relationships plus the first-action reference guards below.

annotateMeaningSchema(schema);
// Returns a clone; changes description annotations only. No mutation/defaulting.
```

No function accepts or generates evaluator answer keys, retries a model call, changes an old assessment, or grants approval. Approval expectations are pinned to the SHA-256 of the existing scoped approval artifact in `checker.mjs` and are not exposed through `index.mjs`.

## Exact approval coverage

- U01 remains the existing permission for six exact original first-action proposals. `permission_analysis` returns the new AI TARGET/USEFULNESS/SCOPE evidence and its requirement reason as a limited signal: `supporting_evidence`, `issue_flagged`, `unresolved`, or `invalid_assessment`. It does **not** assert a deterministic match to U01, approve usefulness, or expect the whole M07 to be aligned. `root_review_needed=true` means the root/reviewer reads these reasons against the already-confirmed source permission. `repeat_user_confirmation_required=false`: the same six proposal permissions are not being asked again.
- U02 compares only `m07_assessment.observed_target=workflow_observation` for the two original R3 outputs. Their old `paper_trace` judgments are retained unchanged. Requirement targets are not expectation fields.
- U03 compares only intent `recognized` and proposal `undetermined` for R1-candidate and R2-candidate: four fields total. Necessity and all other fields are unapproved by this message.
- All six U02/U03 field comparisons require the original slot, arm, exact input bytes, exact output bytes and first-action ID. Invalid response structure prevents field matching. A similar new output, the same action ID, a new slot or even whitespace-changed original bytes cannot inherit these expectations.

The checker always retains `new_judge_output_is_user_confirmed=false`, `whole_m07_approved=false`, `user_final=not_run`, `approval_expanded=false`, `R3_B=undetermined`, and `M1_complete=false`. A matching AI judgment is not a new user approval.

## Validation changes and preserved behavior

The original V03 validator is called first. All existing shape, real source line, exact quote, own-property JSON Pointer, action identity, recheck, future necessity/intent/proposal, and aggregate verdict checks remain in place. Required future comparison cannot be replaced by preparation. Recognized intent can coexist with undetermined proposal clarity; optional uncertainty remains nonblocking.

New `MP01` checks apply in review mode:

1. Every observed-target ref must be inside the unique actual `order=1` action.
2. Every M07 check must include at least one first-action ref.
3. A later action cannot substantiate an M07 check. A finding may accompany first-action check evidence as auxiliary context but cannot replace it.

The existing first-action-only future refs are preserved. Actual recheck references and not-applicable relationships remain valid. `MP02` rejects derived baseline fields as original output evidence. The six unchanged original assessments passed these guards; no legacy status/target was rewritten to make them pass.

`passed` means structural/reference consistency only. The code does not prove the target classification, a source inference, first-action permission, usefulness, or overall natural-language correctness. The old R3 `paper_trace` assessments therefore still pass structural validation while their U02 comparisons report the preserved difference.

## Later fullflow integration hooks

`materials.mjs` exports `candidateComparisonPrompt`, `meaningRubric`, `commonInstructions`, `outputSchema`, `baselineInstructions`, and `baselineOutputSchema`. `baseline-contract.mjs` exposes the baseline names `outputSchema`, `instructions`, `meaningRequest`, and `validateBaselineMeaning`. Their explicit API names are also exported by `index.mjs`:

```js
prepareBaselineFullflowRequest({inputBytes, outputBytes});
validateBaselineFullflowResponse({inputBytes, outputBytes, response});
```

The baseline fullflow hooks retain the old B-M01–B-M08 checks, real source/output quotes, hashes, non-review handling and review M07 validation. Its request omits development expectation properties.

These are integration hooks, not a replacement execution controller. A separately versioned fullflow provider still needs to use these materials/builders/validators and preserve its existing control, receipt and usage handling. Specifically, baseline provider calls to `meaningRequest` in both request creation and saved-evidence rechecks must omit `developmentExpectations`; the new API rejects that argument even when empty. Candidate integration must replace the oracle-bearing payload construction with `prepareMeaningPayload`, use the annotated trusted output schema consistently with its schema-equality guard, and select `validateM07Policy`. Merely appending a prompt while leaving the old oracle-bearing payload path enabled does not integrate this policy. No broad provider/controller clone or actual fullflow run was created here.

## Reproduce local checks

Run from this directory with the installed Node.js:

```powershell
node run-local-checks.mjs
```

This performs no model call. It verifies/materializes seven deterministic prompt/schema files, runs the 39 standalone tests, rechecks 50 explicitly named source/approval/original-artifact fingerprints, and writes local TAP/summary files here. Materialized files are checked byte-for-byte on rerun and never silently overwritten. No historical run tree is traversed.

`materialized-manifest.json` records all seven material hashes. `preservation-before.json` records the initial 48 explicit originals; `preservation-dependencies-before.json` records two additional read-only baseline validator dependencies discovered during implementation. `local-checks/preservation-after.json` records all 50 after checks. The scoped approval artifact itself and all six originals' input/output/prior meaning records/raw assessments are included.

`local-checks/red.tap` records 37 tests before implementation (19 passed, 18 expected failures). `red-leakage.tap` records the later nested non-schema metadata test failing before the schema guard. `failed-projection-schema.tap` and its summary preserve the intermediate projection-schema failure, fixed without creating nonexistent F01 origin metadata. `green.tap` and `summary.json` record the final 39/39 pass. No semantic model test, focused 18-run execution, fullflow evaluation or M1 completion is claimed.
