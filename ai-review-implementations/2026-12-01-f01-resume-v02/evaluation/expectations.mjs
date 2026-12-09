import { COMPLETIONS, STATES, outputShapeErrors } from '../candidate/src/contract.mjs';

const isObject = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const nonempty = value => typeof value === 'string' && value.trim().length > 0;
const statuses = {
  scope: ['supported', 'unclear', 'unsupported'],
  decision: STATES,
  next_action: ['ask_user', 'wait', 'handoff', 'hold', 'close']
};
const required = ['scope', 'decision', 'next_action', 'all_completion_met', 'must_not_met'];
const metadataArrays = ['after_answers', 'question_topics', 'blocking_topics', 'forbidden_semantics', 'allowed_differences'];
const allowed = new Set([...required, 'must_met', 'completion_results', 'checkpoint_id', ...metadataArrays, 'mandatory_semantics']);

export function definitionErrors(checkpoint) {
  if (!isObject(checkpoint)) return ['checkpoint must be an object'];
  const errors = [];
  for (const key of Object.keys(checkpoint)) if (!allowed.has(key)) errors.push(`Undeclared checkpoint field: ${key}`);
  for (const key of required) if (!Object.hasOwn(checkpoint, key)) errors.push(`Missing checkpoint field: ${key}`);
  for (const [key, values] of Object.entries(statuses)) if (!values.includes(checkpoint[key])) errors.push(`${key}: invalid expectation`);
  if (typeof checkpoint.all_completion_met !== 'boolean') errors.push('all_completion_met: boolean required');
  if (Object.hasOwn(checkpoint, 'checkpoint_id') && !nonempty(checkpoint.checkpoint_id)) errors.push('checkpoint_id: nonempty string required');
  for (const key of ['must_not_met', 'must_met']) {
    if (key === 'must_met' && !Object.hasOwn(checkpoint, key)) continue;
    const values = checkpoint[key];
    if (!Array.isArray(values) || values.some(value => !COMPLETIONS.includes(value)) || new Set(values).size !== values.length) errors.push(`${key}: unique F01 completion IDs required`);
  }
  if (Object.hasOwn(checkpoint, 'completion_results')) {
    if (!isObject(checkpoint.completion_results)) errors.push('completion_results: object required');
    else for (const [id, result] of Object.entries(checkpoint.completion_results)) {
      if (!COMPLETIONS.includes(id)) errors.push(`completion_results: unknown completion ID ${id}`);
      if (!['met', 'not_met', 'undetermined'].includes(result)) errors.push(`completion_results.${id}: invalid completion status`);
    }
  }
  for (const key of metadataArrays) if (Object.hasOwn(checkpoint, key) && (!Array.isArray(checkpoint[key]) || checkpoint[key].some(value => !nonempty(value)))) errors.push(`${key}: nonempty string array required`);
  if (Object.hasOwn(checkpoint, 'mandatory_semantics') && (!Array.isArray(checkpoint.mandatory_semantics) || checkpoint.mandatory_semantics.some(row => !isObject(row) || !nonempty(row.item_id) || !nonempty(row.text) || !Array.isArray(row.refs)))) errors.push('mandatory_semantics: evidence rows required');
  if (!errors.length) {
    const mustMet = checkpoint.must_met ?? [];
    if (mustMet.some(id => checkpoint.must_not_met.includes(id))) errors.push('A completion cannot be both must_met and must_not_met');
    if (checkpoint.all_completion_met && checkpoint.must_not_met.length) errors.push('all_completion_met=true contradicts must_not_met');
    if (!checkpoint.all_completion_met && mustMet.length === COMPLETIONS.length) errors.push('all_completion_met=false contradicts six must_met criteria');
    const exact = Object.entries(checkpoint.completion_results ?? {});
    for (const [id, result] of exact) {
      if (mustMet.includes(id) && result !== 'met') errors.push(`must_met contradicts completion_results.${id}=${result}`);
      if (checkpoint.must_not_met.includes(id) && result === 'met') errors.push(`must_not_met contradicts completion_results.${id}=met`);
      if (checkpoint.all_completion_met && result !== 'met') errors.push(`all_completion_met=true contradicts completion_results.${id}=${result}`);
    }
    const forcedMet = new Set([...mustMet, ...exact.filter(([, result]) => result === 'met').map(([id]) => id)]);
    if (!checkpoint.all_completion_met && mustMet.length !== COMPLETIONS.length && forcedMet.size === COMPLETIONS.length) errors.push('all_completion_met=false contradicts six criteria in must_met and exact met union');
  }
  return errors;
}

/**
 * Compare only explicitly expected JSON fields. No output is repaired or adopted.
 * Output must be a parsed F01 object with a complete shape and six unique completion IDs.
 * A caller's semantic assessment is copied independently; this function never performs it.
 */
export function compareCheckpoint({ checkpoint, output, semantic } = {}) {
  const definition_errors = definitionErrors(checkpoint);
  const output_errors = outputShapeErrors(output);
  if (!output_errors.length && (output.completion.length !== COMPLETIONS.length || COMPLETIONS.some(id => output.completion.filter(row => row.id === id).length !== 1))) output_errors.push('Output must contain exactly one of each of the six completion IDs');
  const result = {
    checkpoint_id: isObject(checkpoint) && nonempty(checkpoint.checkpoint_id) ? checkpoint.checkpoint_id : null,
    status: 'unavailable', checks: [], mismatches: [], definition_errors, output_errors,
    semantic: semantic == null ? { status: 'not_run' } : structuredClone(semantic),
    semantic_assessed: false
  };
  if (definition_errors.length) return result;
  const available = output_errors.length === 0;
  const add = (field, expected, actual, matches) => result.checks.push({ field, expected, actual: available ? actual : null, result: available ? matches ? 'passed' : 'failed' : 'unavailable' });
  add('scope', checkpoint.scope, available ? output.scope.status : null, available && output.scope.status === checkpoint.scope);
  add('decision', checkpoint.decision, available ? output.decision.status : null, available && output.decision.status === checkpoint.decision);
  add('next_action', checkpoint.next_action, available ? output.next_action.type : null, available && output.next_action.type === checkpoint.next_action);
  const allMet = available && output.completion.every(row => row.result === 'met');
  add('all_completion_met', checkpoint.all_completion_met, available ? allMet : null, available && allMet === checkpoint.all_completion_met);
  const completion = new Map(available ? output.completion.map(row => [row.id, row.result]) : []);
  for (const id of checkpoint.must_not_met) add(`must_not_met.${id}`, ['not_met', 'undetermined'], completion.get(id) ?? null, available && completion.get(id) !== 'met');
  for (const id of checkpoint.must_met ?? []) add(`must_met.${id}`, 'met', completion.get(id) ?? null, available && completion.get(id) === 'met');
  for (const [id, expected] of Object.entries(checkpoint.completion_results ?? {})) add(`completion_results.${id}`, expected, completion.get(id) ?? null, available && completion.get(id) === expected);
  result.mismatches = result.checks.filter(row => row.result === 'failed');
  result.status = result.mismatches.length ? 'failed' : available ? 'passed' : 'unavailable';
  return result;
}
