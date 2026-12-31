import assert from 'node:assert/strict';
import {makeReviewRequest, validateReviewResponse} from '../../wholeflow-f01-stage-contract-v01/meaning.mjs';
import {assertStageReviewRequest} from '../../wholeflow-f01-stage-contract-v01/stage-policy.mjs';
import {f01MeaningEnvelope, validateF01MeaningEnvelope} from './materials.mjs';

/** Add only the model-facing policy envelope; keep the original reviewed bytes intact. */
export function makeBoundReviewRequest(args, context, bundle) {
  const base = makeReviewRequest(args, context, bundle);
  assert.equal(Object.hasOwn(base, 'meaning_judgment_policy'), false, 'Original request already has a meaning policy');
  return {...base, meaning_judgment_policy: f01MeaningEnvelope()};
}

export function assertBoundReviewRequest(request) {
  validateF01MeaningEnvelope(request?.meaning_judgment_policy);
  const base = structuredClone(request);
  delete base.meaning_judgment_policy;
  assertStageReviewRequest(base);
  return base;
}

export function validateBoundReview(request, response) {
  return validateReviewResponse(assertBoundReviewRequest(request), response);
}
