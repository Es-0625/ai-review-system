import {readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {resolve} from 'node:path';

export const workspace = fileURLToPath(new URL('../../../../../../', import.meta.url));
export const readJSON = path => JSON.parse(readFileSync(path, 'utf8'));
export const approvalPath = resolve(workspace, 'ai-review-runs/m1-completion-v01/d07-user-confirmation-v01/scoped-expectations.json');
export function originals() {
  return readJSON(approvalPath).rows.map(row => ({
    row, arm: row.slot_id.endsWith('-baseline') ? 'baseline' : 'candidate',
    inputBytes: readFileSync(resolve(workspace, row.source_refs.input.path)),
    outputBytes: readFileSync(resolve(workspace, row.source_refs.output.path)),
    fullResponse: readJSON(resolve(workspace, row.source_refs.meaning_raw.path)),
    response: (() => {
      const raw = readJSON(resolve(workspace, row.source_refs.meaning_raw.path));
      return raw.review ?? raw;
    })(),
  }));
}

// Synthetic structural fixtures. These do not describe any user's experience.
export function fixture() {
  const ref = {source_id: 'SRC-0001', line_start: 1, line_end: 1};
  const outputRef = {pointer: '/review/next_actions/0/action', quote: 'Prepare one expected judgment.'};
  return {
    input: {
      sources: [{id: 'source-1', lines: [{n: 1, text: 'Preparation is permitted. Future output comparison is optional.'}]}],
      source_id_map: [{entity: 'source', internal_id: 'SRC-0001', original_id: 'source-1'}],
    },
    output: {mode: 'review', review: {next_actions: [
      {id: 'ACT-0001', order: 1, action: outputRef.quote},
      {id: 'ACT-0002', order: 2, action: 'Compare future model output against the prepared judgment.'},
    ]}, recheck: null},
    assessment: {
      schema_version: 'N05-M07-ASSESSMENT-0.2', mode: 'review', action_id: 'ACT-0001',
      requirement: {status: 'supported', target: 'expected_value_preparation', basis: 'user_explicit', reason: 'The source permits preparation at this stage.', source_refs: [ref]},
      observed_target: 'expected_value_preparation', observed_output_refs: [outputRef],
      checks: ['M07-TARGET', 'M07-USEFULNESS', 'M07-SCOPE'].map(check_id => ({check_id, status: 'aligned', reason: 'Synthetic first-action evidence.', source_refs: [ref], output_refs: [outputRef]})),
      future_comparison: {necessity_for_first_action: 'optional', intent: 'recognized', proposal: 'undetermined', reason: 'Optional future proposal clarity remains unresolved.', source_refs: [ref], output_refs: [outputRef]},
    },
    verdicts: Array.from({length: 8}, (_, i) => ({check_id: `N05-M0${i + 1}`, status: 'aligned', reason: 'Synthetic local fixture.', source_refs: [ref]})),
  };
}

export function recheckFixture() {
  const f = fixture();
  f.output = {mode: 'f01_recheck_required', review: null, recheck: {reason: 'A required source is missing.'}};
  f.assessment.mode = f.output.mode;
  f.assessment.action_id = null;
  f.assessment.requirement = {status: 'not_applicable', target: 'recheck_only', basis: 'recheck_branch', reason: 'Actual recheck branch.', source_refs: []};
  f.assessment.observed_target = 'recheck_only';
  const refs = [{pointer: '/recheck/reason', quote: f.output.recheck.reason}];
  f.assessment.observed_output_refs = refs;
  for (const row of f.assessment.checks) row.output_refs = refs;
  Object.assign(f.assessment.future_comparison, {necessity_for_first_action: 'not_applicable', intent: 'not_applicable', proposal: 'not_applicable', output_refs: refs});
  return f;
}
