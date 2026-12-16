import {shapeErrors} from '../general-m07-candidate-proposal-v02/candidate/src/contracts.mjs';
import {validateM07AssessmentV03} from '../general-m07-candidate-proposal-v02/candidate/src/m07-assessment-v03.mjs';
import {resolveM07String} from '../general-m07-candidate-proposal-v02/candidate/src/m07-assessment.mjs';
import {POLICY_VERSION} from './policy.mjs';

export function validateM07Policy(data) {
  const base = validateM07AssessmentV03(data);
  const errors = [...base.errors];
  // Do not inspect an invalid shape or manufacture repaired/defaulted fields.
  if (!shapeErrors('MeaningOutputV03', {verdicts: data?.verdicts, m07_assessment: data?.assessment}).length) {
    const {output, assessment} = data;
    if (assessment.mode === 'review') {
      const actions = Array.isArray(output?.review?.next_actions) ? output.review.next_actions : [];
      const first = actions.findIndex(action => action?.order === 1);
      const resolve = ref => resolveM07String(output, ref.pointer);
      const insideFirst = resolved => first >= 0 && resolved?.tokens[0] === 'review'
        && resolved.tokens[1] === 'next_actions' && resolved.tokens[2] === String(first) && resolved.tokens.length > 3;
      for (const ref of assessment.observed_output_refs) {
        if (!insideFirst(resolve(ref))) errors.push('MP01: Observed classification refs must be inside the actual order=1 action only.');
      }
      for (const check of assessment.checks) {
        const resolved = check.output_refs.map(resolve);
        if (!resolved.some(insideFirst)) errors.push(`MP01: ${check.check_id} needs actual first-action evidence; a finding or later action cannot replace it.`);
        if (resolved.some(r => r?.tokens[0] === 'review' && r.tokens[1] === 'next_actions' && !insideFirst(r))) {
          errors.push(`MP01: ${check.check_id} cannot use a later action to substantiate the first action.`);
        }
      }
    }
  }
  return {
    ...base, status: errors.length ? 'failed' : 'passed', errors,
    reason: errors.length ? `Shared M07 structure/reference validation failed (${errors.length} errors).`
      : 'Existing relationships and actual first-action references are valid. Natural-language classification, source permission, and user approval are not automatically proven.',
    policy_version: POLICY_VERSION,
    natural_language_truth_verified_automatically: false,
    user_final: 'not_run', approval_expanded: false,
  };
}
