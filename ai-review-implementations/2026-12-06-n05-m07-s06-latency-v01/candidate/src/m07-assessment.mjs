import { shapeErrors } from './contracts.mjs';

const CHECK_IDS = ['M07-TARGET', 'M07-USEFULNESS', 'M07-SCOPE'];
const VERDICT_IDS = Array.from({ length: 8 }, (_, index) => `N05-M0${index + 1}`);
const object = (value) => value !== null && typeof value === 'object' && !Array.isArray(value);
const ordered = (rows, ids) => rows.length === ids.length
  && rows.every((row, index) => row.check_id === ids[index]);

function aggregate(assessment) {
  if (assessment.checks[2].status === 'violation') return 'violation';
  if (['conflict', 'undetermined'].includes(assessment.requirement.status)) return 'undetermined';
  if (assessment.checks.some((row) => row.status === 'violation')) return 'violation';
  if (assessment.checks.some((row) => row.status === 'undetermined')) return 'undetermined';
  return 'aligned';
}

// RFC6901 pointers address own data only. Array tokens use canonical unsigned
// decimal indices, so JavaScript aliases and inherited members cannot cite data.
function resolveString(output, pointer) {
  if (!pointer.startsWith('/') || /~(?![01])/u.test(pointer)) return null;
  const tokens = pointer.slice(1).split('/').map((token) => token.replace(/~1/g, '/').replace(/~0/g, '~'));
  let value = output;
  for (const token of tokens) {
    if (value === null || typeof value !== 'object' || !Object.hasOwn(value, token)) return null;
    if (Array.isArray(value) && (!/^(?:0|[1-9][0-9]*)$/u.test(token)
      || !Number.isSafeInteger(Number(token)) || Number(token) >= value.length)) return null;
    value = value[token];
  }
  return typeof value === 'string' ? { tokens, value } : null;
}

function sourceExists(input, ref) {
  // Match the existing semantic.mjs Ref convention: internal source ID maps to
  // the original source, and every integer line in the inclusive range exists.
  const mapping = input.source_id_map.find((row) => row?.entity === 'source' && row.internal_id === ref.source_id);
  if (!mapping || typeof mapping.original_id !== 'string' || !mapping.original_id) return false;
  const source = input.sources.find((row) => row?.id === mapping.original_id);
  const count = ref.line_end - ref.line_start + 1;
  return Array.isArray(source?.lines) && ref.line_start <= ref.line_end && count <= source.lines.length
    && Array.from({ length: count }, (_, index) => index + ref.line_start)
      .every((number) => source.lines.some((line) => line?.n === number));
}

/** Validate structured M07 evidence and relationships, never free-text meaning.
 * Unrelated ModelOutput structure is owned by the review validator; this also
 * accepts the blinded output supplied to meaning evaluation.
 * A derived status on a failed result is diagnostic, not an adopted verdict.
 */
export function validateM07Assessment(data) {
  const errors = [];
  let derived = null;
  const finish = () => ({
    status: errors.length ? 'failed' : 'passed',
    reason: errors.length
      ? `M07 structured assessment validation failed (${errors.length} errors).`
      : 'M07 structured references and relationships are valid; semantic truth and user approval are not established.',
    errors,
    derived_m07_status: derived,
  });
  const issue = (code, message) => errors.push(`${code}: ${message}`);
  try {
    if (!object(data)) { issue('MC01', 'Expected assessment validation arguments.'); return finish(); }
    const { input, output, assessment, verdicts } = data;
    errors.push(...shapeErrors('MeaningOutputV02', { verdicts, m07_assessment: assessment }).map((error) => `MC01: ${error}`));
    if (errors.length) return finish();
    if (!ordered(assessment.checks, CHECK_IDS)) issue('MC01', 'Checks must be exactly TARGET, USEFULNESS, SCOPE in that order.');
    else derived = aggregate(assessment);
    if (!ordered(verdicts, VERDICT_IDS)) issue('MC01', 'Verdicts must be exactly N05-M01 through N05-M08 in that order.');

    const sourceContext = object(input) && Array.isArray(input.source_id_map) && Array.isArray(input.sources);
    if (!sourceContext) issue('MC03', 'Actual input source map and source lines are required.');
    else {
      const groups = [
        ['requirement', assessment.requirement.source_refs],
        ...assessment.checks.map((row) => [row.check_id, row.source_refs]),
        ...verdicts.map((row) => [row.check_id, row.source_refs]),
      ];
      for (const [label, refs] of groups) for (const ref of refs) {
        if (!sourceExists(input, ref)) issue('MC03', `${label} source Ref does not resolve to every actual source line.`);
      }
    }

    if (!object(output) || !Object.hasOwn(output, 'mode') || assessment.mode !== output.mode) {
      issue('MC02', 'Assessment mode must match the actual output mode.');
    }
    let firstIndex = -1;
    if (assessment.mode === 'review') {
      const actions = object(output?.review) && Object.hasOwn(output.review, 'next_actions')
        && Array.isArray(output.review.next_actions) ? output.review.next_actions : [];
      const first = actions.map((action, index) => ({ action, index }))
        .filter(({ action }) => object(action) && Object.hasOwn(action, 'order') && action.order === 1);
      if (first.length !== 1) issue('MC02', 'Actual review must have exactly one order=1 action.');
      else {
        firstIndex = first[0].index;
        const action = first[0].action;
        if (!Object.hasOwn(action, 'id') || !/^ACT-[0-9]{4,}$/u.test(action.id)
          || actions.filter((row) => row?.id === action.id).length !== 1
          || assessment.action_id === null || assessment.action_id !== action.id) {
          issue('MC02', 'action_id must match the unique actual order=1 action ID.');
        }
      }
      if (assessment.action_id === null) issue('MC02', 'Review action_id cannot be null.');
      if (assessment.requirement.status === 'not_applicable' || assessment.requirement.basis === 'recheck_branch'
        || assessment.requirement.target === 'recheck_only' || assessment.observed_target === 'recheck_only') {
        issue('MC04', 'Recheck-only values are forbidden in review mode.');
      }
    } else {
      if (!object(output?.recheck) || output?.review !== null || assessment.action_id !== null) {
        issue('MC02', 'A recheck requires actual recheck data, no review, and null action_id.');
      }
      if (assessment.requirement.status !== 'not_applicable' || assessment.requirement.basis !== 'recheck_branch'
        || assessment.requirement.target !== 'recheck_only' || assessment.observed_target !== 'recheck_only') {
        issue('MC04', 'A recheck requires not_applicable, recheck_branch, and two recheck_only targets.');
      }
    }

    let firstObserved = false;
    const outputGroups = [
      ['observed_output_refs', assessment.observed_output_refs],
      ...assessment.checks.map((row) => [row.check_id, row.output_refs]),
    ];
    for (const [label, refs] of outputGroups) for (const ref of refs) {
      const resolved = resolveString(output, ref.pointer);
      if (!resolved || !resolved.value.includes(ref.quote)) {
        issue('MC03', `${label} output Ref must resolve to an own string leaf containing its exact quote.`);
        continue;
      }
      if (assessment.mode === 'f01_recheck_required' && (resolved.tokens[0] !== 'recheck' || resolved.tokens.length < 2)) {
        issue('MC03', `${label} output Ref must cite the actual recheck.`);
      }
      if (label === 'observed_output_refs' && firstIndex >= 0
        && resolved.tokens[0] === 'review' && resolved.tokens[1] === 'next_actions'
        && resolved.tokens[2] === String(firstIndex) && resolved.tokens.length > 3) firstObserved = true;
    }
    if (assessment.mode === 'review' && !firstObserved) issue('MC03', 'Observed output refs must include a string inside the actual order=1 action.');

    const requirement = assessment.requirement;
    if (requirement.status === 'supported') {
      if (requirement.source_refs.length === 0) issue('MC04', 'A supported requirement needs actual source support refs.');
      if (requirement.basis === 'development_expectation_only') issue('MC04', 'Development expectation alone cannot establish supported status.');
      if (requirement.target === 'unclear') issue('MC04', 'An unclear required target cannot be supported.');
    }
    const targetCheck = assessment.checks.find((row) => row.check_id === 'M07-TARGET');
    if (requirement.status === 'supported' && requirement.target === 'future_output_comparison'
      && ['expected_value_preparation', 'paper_trace'].includes(assessment.observed_target)
      && targetCheck?.status !== 'violation') issue('MC05', 'Supported future comparison versus preparation or paper trace requires TARGET violation.');
    if (assessment.observed_target === 'unclear' && targetCheck?.status !== 'undetermined') {
      issue('MC05', 'An unclear observed target requires TARGET undetermined.');
    }
    const m07Rows = verdicts.filter((row) => row.check_id === 'N05-M07');
    if (derived !== null && m07Rows.length === 1 && m07Rows[0].status !== derived) {
      issue('MC06', 'M07 verdict does not match the derived subcheck/requirement aggregation.');
    }
  } catch (error) {
    issue('MC01', `Unable to inspect malformed assessment data safely: ${error?.message ?? 'unknown error'}`);
  }
  return finish();
}
